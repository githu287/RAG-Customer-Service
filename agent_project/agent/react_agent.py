from langchain.agents import create_agent
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import (rag_summarize, get_weather, get_user_location, get_user_id,
                                     get_current_month, fetch_external_data, fill_context_for_report)
from agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch


class ReactAgent:
    def __init__(self):
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=[rag_summarize, get_weather, get_user_location, get_user_id,
                   get_current_month, fetch_external_data, fill_context_for_report],
            middleware=[monitor_tool, log_before_model, report_prompt_switch],
        )
    # 执行智能客服响应
    def execute_stream(self, query: str, history: list[dict] | None = None):
        messages = list(history or []) # 复制历史消息
        messages.append({"role": "user", "content": query}) # 添加用户输入

        input_dict = {
            "messages": messages,
        }
 # 第三个参数context就是上下文runtime中的信息，就是我们做提示词切换的标记
# 关于 context 的使用
#  - 工具调用监控 ：
# - 中间件 monitor_tool 会监控工具调用
# - 当调用 fill_context_for_report 工具时，会修改 context["report"] = True
# - 动态提示词切换 ： 
# - 中间件 report_prompt_switch 会检查 context 中的 report 值
# - 根据值的不同，切换使用系统提示词或报告生成提示词
        # chunk：代表每一个模型生成的响应片段，如北京今天的天气怎么样？
        # 首先Agent"决定"调用get_weather工具生成第一个chunk,
        # 然后Agent调用get_weather工具，获取北京的天气信息，生成第二个chunk，如"北京今天天气晴朗，温度45度氏氏度"
        # 以此类推，直到生成完整响应，每一个chunk都代表每一个步骤的响应 
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            # 每个chunk都代表一个步骤的响应，我们只需要关注最后一个消息
            latest_message = chunk["messages"][-1]
            if latest_message.content: 
                # - 使用 yield 关键字创建生成器函数，支持流式输出- 允许前端（Streamlit）实时显示生成的内容，提升用户体验
                yield latest_message.content.strip() + "\n" # 返回当前步骤的响应，每个步骤之间用换行符隔开


if __name__ == '__main__':
    agent = ReactAgent()

    for chunk in agent.execute_stream("给我生成我的使用报告"):
        print(chunk, end="", flush=True)
