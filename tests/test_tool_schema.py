import pytest

from llm import tool_schema


def test_tools_have_unique_names():
    names = [t["function"]["name"] for t in tool_schema.TOOLS]
    assert len(names) == len(set(names))
    assert set(names) == {"check_amount_tool", "check_country_tool",
                          "check_anomaly_tool", "check_velocity_tool"}


def test_tool_map_covers_all_tools():
    for t in tool_schema.TOOLS:
        assert t["function"]["name"] in tool_schema.TOOL_MAP


def test_check_velocity():
    assert tool_schema.check_velocity(0) == 0
    assert tool_schema.check_velocity(6) == 2
    assert tool_schema.check_velocity(11) == 3


def test_check_anomaly_score_normalize():
    assert tool_schema.check_anomaly_score(50000) == 3
    assert tool_schema.check_anomaly_score(300) == 0


def test_anthropic_adapter_shape():
    adapted = tool_schema.to_anthropic_tools()
    assert len(adapted) == len(tool_schema.TOOLS)
    assert adapted[0]["name"] == tool_schema.TOOLS[0]["function"]["name"]
    assert "input_schema" in adapted[0]
    assert "type" not in adapted[0]


def test_gemini_adapter_shape():
    decls = tool_schema.to_gemini_declarations()
    assert len(decls) == len(tool_schema.TOOLS)
    for d in decls:
        assert {"name", "description", "parameters"} <= set(d.keys())
        assert d["parameters"]["type"] == "object"


def test_serialize_tool_result():
    assert tool_schema.serialize_tool_result(3) == "3"
    assert tool_schema.serialize_tool_result({"a": 1}) == '{"a": 1}'