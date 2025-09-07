目前的版本是一个概念验证版本，验证了多Agent协作解决算法学习的可行性

下一步将集成上下文记忆和MCP协议

```
cd moly
cargo --release run
cd ../examples/code-agent-creation
dora up
dora build code_agent_creation_server_dataflow.yml
dora start code_agent_creation_server_dataflow.yml
```
