import streamlit as st
from agent.react_agent import ReactAgent
from rag.vector_store import VectorStoreService
from utils.chat_history_store import append_message, load_messages

SESSION_ID = "user_001"

# 初始化会话状态
def init_session_state():
    if "agent" not in st.session_state:
        st.session_state["agent"] = ReactAgent()

    if "vector_store" not in st.session_state:
        st.session_state["vector_store"] = VectorStoreService()

    if "message" not in st.session_state:
        history = load_messages(SESSION_ID)
        if not history:
            history = [{"role": "assistant", "content": "你好，有什么可以帮助你？"}]
            append_message(SESSION_ID, "assistant", "你好，有什么可以帮助你？")

        st.session_state["message"] = history

# 执行初始化会话状态
init_session_state()

st.title("扫地机器人智能客服")
st.caption("支持智能问答、工具调用、报告生成、知识库上传和多轮对话")
st.divider()

chat_tab, upload_tab = st.tabs(["智能客服", "知识库上传"])

with chat_tab:
    # 显示历史消息
    for message in st.session_state["message"]:
        # 显示消息在页面中
        st.chat_message(message["role"]).write(message["content"])
    # 显示用户输入框
    prompt = st.chat_input()

    if prompt: #获取用户输入
        # 显示用户输入在页面中
        st.chat_message("user").write(prompt)

        history_for_agent = list(st.session_state["message"]) # 复制历史消息
        response_messages = [] # 存储智能客服响应

        with st.spinner("智能客服思考中..."): # 显示加载状态
            # 执行智能客服响应（st.session_state["agent"]是对应10，11行代码的智能客服实例ReactAgent），然后执行ReactAgent的execute_stream方法
            res_stream = st.session_state["agent"].execute_stream(prompt, history_for_agent)
            # - res_stream存储 execute_stream 方法返回的生成器对象- 后续会通过 capture 函数处理这个生成器，实现流式输出
            def capture(generator, cache_list):
                for chunk in generator:
                    cache_list.append(chunk)
                    for char in chunk:
                        yield char # 和execute_stream方法返回的生成器的逻辑类似，每个字符都返回一次，实现流式输出
            # - 调用 capture 函数，将 res_stream 作为参数，将 response_messages 作为缓存列表
            # - capture 函数会遍历 res_stream 中的每个字符，将其添加到 response_messages 中
            # - 最后返回 response_messages 中的所有字符，实现流式输出
            assistant_text = st.chat_message("assistant").write_stream(capture(res_stream, response_messages))
        # - 最后，将 response_messages 中的所有字符连接起来，得到最终的智能客服响应
        final_answer = assistant_text if isinstance(assistant_text, str) else "".join(response_messages)
        # - 最后，将用户输入和智能客服响应添加到历史消息中
        st.session_state["message"].append({"role": "user", "content": prompt})
        st.session_state["message"].append({"role": "assistant", "content": final_answer})
        append_message(SESSION_ID, "user", prompt) # 将用户输入添加到历史消息中
        append_message(SESSION_ID, "assistant", final_answer) # 将智能客服响应添加到历史消息中
# 知识库上传
with upload_tab:
    st.subheader("上传 TXT 知识文件")
    uploader_file = st.file_uploader(
        "请选择 TXT 文件",
        type=["txt"],
        accept_multiple_files=False,
    )
    
    # 检查是否选择了文件
    if uploader_file is not None:
        file_name = uploader_file.name
        file_type = uploader_file.type
        file_size = uploader_file.size / 1024

        st.write(f"文件名：{file_name}")
        st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")
        # 读取文件内容
        text = uploader_file.getvalue().decode("utf-8")
        # 载入知识库
        if st.button("载入知识库", type="primary"):
            with st.spinner("正在载入知识库..."):
                # 载入知识库，和上面的第59行代码相同，只是参数不同，所以这里直接调用upload_by_str方法
                # - 调用upload_by_str方法，将文件内容作为参数，将文件名作为参数，将文件内容加入到向量库中
                result = st.session_state["vector_store"].upload_by_str(text, file_name)
            st.success(result)
