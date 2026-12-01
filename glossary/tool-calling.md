---
term: Tool calling (function calling)
aliases: [function calling, tool use, gọi công cụ]
definition: "Cơ chế mô hình trả về yêu cầu gọi công cụ có cấu trúc (tên và tham số); runtime thực thi và trả kết quả lại để mô hình tiếp tục."
tags: [agent, tools, llm]
sources:
  - title: "Anthropic: Tool use with Claude"
    url: "https://docs.anthropic.com/en/docs/build-with-claude/tool-use"
    kind: official
  - title: "Model Context Protocol"
    url: "https://modelcontextprotocol.io/"
    kind: official
related_lessons: [llm-engineering/tool-calling-and-agent-loop]
---

Mô hình chỉ đề xuất; việc kiểm tra và thực thi nằm ở runtime của bạn.
