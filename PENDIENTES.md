# Pendientes

- **Conectores MCP.** Integrar el protocolo Model Context Protocol para conectar el agente con servicios externos.
- **Mapa del proyecto para más lenguajes.** Hoy cubre Python, JavaScript, TypeScript y HTML.
- **Actualización automática del mapa.** Que el mapa se regenere al cambiar un archivo, y no solo antes de cada petición.

- **MCP fase 3:** que el modelo use las herramientas de lectura de los servidores MCP en marcha (`read_text_file`, `list_directory`, `search_files`, `get_file_info`). Las de escritura (`write_file`, `edit_file`, `move_file`, `copy_file`, `append_file`, `create_directory`) no se le ofrecen al modelo hasta decidirlo. Si se habilitan, cada una pide confirmación `[s/N]`.
