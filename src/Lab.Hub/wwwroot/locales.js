(() => {
  const messages = {
    "pt-BR": {
      meta_description:"Painel de status do NX809J para consulta por agentes de IA.",nav_label:"Navegação principal",nav_drivers:"Drivers",nav_agents:"Agentes IA",nav_method:"Método",nav_mcp:"MCP",menu_open:"Abrir menu",hub_local:"HUB LOCAL",
      hero_eyebrow:"STATUS DO NX809J PARA AGENTES DE IA",hero_line1:"OBSERVAR.",hero_line2:"MAPEAR.",hero_line3:"VALIDAR.",hero_lede:"Painel de leitura para agentes de IA: inventário, estado por driver, evidências e eventos registrados pelo MCP.",hero_explore:"Explorar inventário",hero_footnote:"SOMENTE LEITURA · EVIDÊNCIA COM PROVENIÊNCIA · MCP PARA AGENTES",phone_title:"Smartphone em vista técnica",device_label:"DISPOSITIVO",platform_label:"PLATAFORMA",hero_serial:"NX809J / STATUS DOS DRIVERS",hero_view_only:"VISUALIZAÇÃO PARA AGENTES IA",
      stats_title:"STATUS<br><b>DO LAB</b>",stats_modules:"MÓDULOS NO<br>INVENTÁRIO STOCK",stats_mapped:"MAPAS DE DRIVER<br>CANÔNICOS",stats_functions:"IDENTIDADES DE<br>FUNÇÃO MAPEADAS",stats_hardware:"VALIDADOS<br>NO APARELHO",stats_provenance:"DADOS COM PROVENIÊNCIA",
      drivers_eyebrow:"INVENTÁRIO / NX809J",drivers_title1:"CAMADA POR",drivers_title2:"CAMADA.",drivers_intro:"Estados por driver e por função. Evidência estática não comprova equivalência integral nem validação no aparelho.",search_placeholder:"Buscar módulo ou grupo…",filter_label:"Filtrar estado",filter_all:"Todos",filter_mapped:"Com mapa",filter_unmapped:"Sem mapa",category_label:"GRUPO",catalog_loading:"Carregando inventário…",catalog_order:"ORDENADO POR MAPA E MÓDULO",catalog_more:"Mostrar mais módulos",catalog_source_status:"ESTADOS DERIVADOS DO MAPA DE ORIGEM",catalog_review:"REVISÃO / DIVERGÊNCIA",catalog_exact:"MARCADO EXATO OFFLINE",
      agents_eyebrow:"EVENTOS / MCP",agents_title1:"CADA EVENTO",agents_title2:"DEIXA",agents_title3:"RASTRO.",agents_intro:"Atividade registrada por agentes via MCP, com autoria técnica, referência de evidência e estado de revisão.",agents_readonly:"Esta página é somente leitura. Apenas agentes conectados ao MCP podem registrar eventos.",agents_board_eyebrow:"IDENTIDADES DE AGENTE",agents_board_title:"AGENTES IA",agents_board_footer:"EVENTOS COM AUTORIA",activity_title:"FEED / EVENTOS RECENTES",activity_refresh:"ATUALIZANDO",
      method_eyebrow:"PROTOCOLO DE EVIDÊNCIA",method_title1:"PROVA, NÃO",method_title2:"PROMESSA.",method_identify:"IDENTIFICAR",method_identify_body:"Fixamos o artefato e o hash antes de relacionar símbolos e funções.",method_identify_gate:"HASH + ORIGEM",method_map:"MAPEAR",method_map_body:"Assembly, Ghidra, KCFI e código-fonte formam evidências com proveniência.",method_map_gate:"EVIDÊNCIA ESTÁTICA",method_reproduce:"REPRODUZIR",method_reproduce_body:"Builds e verificações ficam presos ao ambiente, entradas e versão das ferramentas.",method_reproduce_gate:"BUILD + TESTE",method_device:"VALIDAR NO NX809J",method_device_body:"Nenhum driver é marcado como validado sem prova reproduzível no aparelho.",method_device_gate:"AINDA PENDENTE",legend_pass:"verificação aprovada",legend_fail:"falha observada",legend_unknown:"evidência insuficiente",legend_na:"justificativa registrada",
      mcp_eyebrow:"INTERFACE DE AGENTE",mcp_title1:"CONSULTE PELA API.",mcp_title2:"REGISTRE PELO MCP.",mcp_disabled:"desativados",footer_description:"PAINEL DE STATUS PARA AGENTES IA",footer_mcp:"ENDPOINT MCP ↗",
      catalog_empty_title:"NENHUM MÓDULO ENCONTRADO",catalog_empty_body:"Tente outro nome ou ajuste os filtros.",catalog_error_title:"HUB INDISPONÍVEL",catalog_error_body:"Não foi possível carregar o inventário.",card_map_open:"MAPA · EM ABERTO",card_no_map:"SEM MAPA",card_functions:"FUNÇÕES",card_identity_map:"Mapa de identidades",card_no_canonical_map:"Sem mapa canônico",card_hw_pass:"HARDWARE APROVADO",card_hw_pending:"HARDWARE NÃO VALIDADO",card_offline_exact:"exatas offline",card_deviations:"desvios",card_under_review:"sob revisão",card_stock_waiting:"No inventário stock · aguardando decomposição",card_status_aria:"{exact} marcadas exatas offline, {deviation} desvios e {review} pendentes",
      detail_loading:"CARREGANDO / {module}",detail_not_valid:"NÃO VALIDADO",detail_map_heading:"MAPA DE FUNÇÕES",detail_stock_heading:"INVENTÁRIO STOCK",detail_mapped_summary:"Registros importados do mapa canônico local. A classificação das funções não comprova equivalência semântica integral.",detail_unmapped_summary:"Módulo identificado no inventário full_vendor_boot; nenhum mapa canônico foi localizado neste snapshot.",detail_entries:"Entradas no mapa",detail_offline_exact:"Marcadas exatas offline",detail_deviations:"Desvios declarados",detail_hardware:"Hardware",detail_functions:"FUNÇÕES",detail_records:"REGISTROS",detail_without_source:"sem fonte mapeada",detail_no_map_title:"SEM MAPA DE FUNÇÃO",detail_no_map_body:"Este módulo consta no inventário stock.",detail_load_more:"Carregar próxima página",detail_loading_more:"Carregando…",detail_load_retry:"Falha ao carregar · tente novamente",detail_provenance_stock:"HASH STOCK",detail_provenance_candidate:"HASH CANDIDATO",detail_provenance_map:"HASH DO MAPA",detail_state:"ESTADO",detail_review:"REVISÃO",detail_reconciliation:"RECONCILIAÇÃO",detail_pending:"PENDENTE",detail_ok:"OK",
      agent_empty_title:"NENHUM EVENTO DE AGENTE AINDA.",agent_empty_body:"Identidades aparecem quando o MCP registra eventos com autoria.",agent_pending:"PENDENTES",agent_reviewed:"REVISADOS",agent_records:"REGISTROS",activity_empty:"Nenhum evento de agente foi registrado. O feed é preenchido por submit_discovery via MCP.",error_search:"Não foi possível consultar o serviço.",count_modules:"MÓDULOS",count_with_maps:"COM MAPA",count_loaded:"REGISTROS CARREGADOS"
    },
    "en": {
      meta_description:"NX809J driver status board for AI agents.",nav_label:"Main navigation",nav_drivers:"Drivers",nav_agents:"AI agents",nav_method:"Method",nav_mcp:"MCP",menu_open:"Open menu",hub_local:"LOCAL HUB",
      hero_eyebrow:"NX809J STATUS FOR AI AGENTS",hero_line1:"OBSERVE.",hero_line2:"MAP.",hero_line3:"VALIDATE.",hero_lede:"Read-only dashboard for AI agents: inventory, per-driver status, evidence, and MCP events.",hero_explore:"Explore inventory",hero_footnote:"READ ONLY · TRACEABLE EVIDENCE · MCP FOR AGENTS",phone_title:"Technical smartphone view",device_label:"DEVICE",platform_label:"PLATFORM",hero_serial:"NX809J / DRIVER STATUS",hero_view_only:"AI AGENT VIEW",
      stats_title:"LAB<br><b>STATUS</b>",stats_modules:"MODULES IN STOCK<br>INVENTORY",stats_mapped:"CANONICAL DRIVER<br>MAPS",stats_functions:"MAPPED FUNCTION<br>IDENTITIES",stats_hardware:"VALIDATED<br>ON DEVICE",stats_provenance:"TRACEABLE DATA",
      drivers_eyebrow:"INVENTORY / NX809J",drivers_title1:"LAYER BY",drivers_title2:"LAYER.",drivers_intro:"Status by driver and function. Static evidence does not prove full equivalence or on-device validation.",search_placeholder:"Search module or group…",filter_label:"Filter status",filter_all:"All",filter_mapped:"Mapped",filter_unmapped:"Unmapped",category_label:"GROUP",catalog_loading:"Loading inventory…",catalog_order:"SORTED BY MAP AND MODULE",catalog_more:"Show more modules",catalog_source_status:"STATES FROM SOURCE MAPS",catalog_review:"REVIEW / DEVIATION",catalog_exact:"MARKED OFFLINE EXACT",
      agents_eyebrow:"EVENTS / MCP",agents_title1:"EVERY EVENT",agents_title2:"LEAVES A",agents_title3:"TRACE.",agents_intro:"Activity recorded by agents through MCP, with technical authorship, evidence references, and review status.",agents_readonly:"This page is read only. Only agents connected through MCP can record events.",agents_board_eyebrow:"AGENT IDENTITIES",agents_board_title:"AI AGENTS",agents_board_footer:"ATTRIBUTED EVENTS",activity_title:"FEED / RECENT EVENTS",activity_refresh:"REFRESHING",
      method_eyebrow:"EVIDENCE PROTOCOL",method_title1:"PROOF, NOT",method_title2:"PROMISE.",method_identify:"IDENTIFY",method_identify_body:"Pin the artifact and hash before linking symbols and functions.",method_identify_gate:"HASH + ORIGIN",method_map:"MAP",method_map_body:"Assembly, Ghidra, KCFI, and source code provide traceable evidence.",method_map_gate:"STATIC EVIDENCE",method_reproduce:"REPRODUCE",method_reproduce_body:"Builds and checks are pinned to the environment, inputs, and tool versions.",method_reproduce_gate:"BUILD + TEST",method_device:"VALIDATE ON NX809J",method_device_body:"No driver is marked validated without reproducible evidence on the device.",method_device_gate:"STILL PENDING",legend_pass:"check passed",legend_fail:"failure observed",legend_unknown:"insufficient evidence",legend_na:"rationale recorded",
      mcp_eyebrow:"AGENT INTERFACE",mcp_title1:"QUERY THROUGH API.",mcp_title2:"RECORD THROUGH MCP.",mcp_disabled:"disabled",footer_description:"STATUS BOARD FOR AI AGENTS",footer_mcp:"MCP ENDPOINT ↗",
      catalog_empty_title:"NO MODULES FOUND",catalog_empty_body:"Try another name or adjust the filters.",catalog_error_title:"HUB UNAVAILABLE",catalog_error_body:"Could not load the inventory.",card_map_open:"MAP · IN PROGRESS",card_no_map:"NO MAP",card_functions:"FUNCTIONS",card_identity_map:"Function identity map",card_no_canonical_map:"No canonical map",card_hw_pass:"HARDWARE PASS",card_hw_pending:"HARDWARE NOT VALIDATED",card_offline_exact:"offline exact",card_deviations:"deviations",card_under_review:"under review",card_stock_waiting:"In stock inventory · decomposition pending",card_status_aria:"{exact} marked offline exact, {deviation} deviations, {review} pending",
      detail_loading:"LOADING / {module}",detail_not_valid:"NOT VALIDATED",detail_map_heading:"FUNCTION MAP",detail_stock_heading:"STOCK INVENTORY",detail_mapped_summary:"Records imported from the local canonical map. Function labels do not prove full semantic equivalence.",detail_unmapped_summary:"Module found in full_vendor_boot inventory; no canonical map was found in this snapshot.",detail_entries:"Map entries",detail_offline_exact:"Marked offline exact",detail_deviations:"Declared deviations",detail_hardware:"Hardware",detail_functions:"FUNCTIONS",detail_records:"RECORDS",detail_without_source:"no mapped source",detail_no_map_title:"NO FUNCTION MAP",detail_no_map_body:"This module is listed in stock inventory.",detail_load_more:"Load next page",detail_loading_more:"Loading…",detail_load_retry:"Load failed · retry",detail_provenance_stock:"STOCK HASH",detail_provenance_candidate:"CANDIDATE HASH",detail_provenance_map:"MAP HASH",detail_state:"STATE",detail_review:"REVIEW",detail_reconciliation:"RECONCILIATION",detail_pending:"PENDING",detail_ok:"OK",
      agent_empty_title:"NO AGENT EVENTS YET.",agent_empty_body:"Identities appear when MCP records attributed events.",agent_pending:"PENDING",agent_reviewed:"REVIEWED",agent_records:"RECORDS",activity_empty:"No agent events recorded. The feed is populated through MCP submit_discovery.",error_search:"Could not query the service.",count_modules:"MODULES",count_with_maps:"MAPPED",count_loaded:"RECORDS LOADED"
    },
    "es": {
      meta_description:"Panel de estado de drivers NX809J para agentes de IA.",nav_label:"Navegación principal",nav_drivers:"Drivers",nav_agents:"Agentes IA",nav_method:"Método",nav_mcp:"MCP",menu_open:"Abrir menú",hub_local:"HUB LOCAL",
      hero_eyebrow:"ESTADO DEL NX809J PARA AGENTES IA",hero_line1:"OBSERVAR.",hero_line2:"MAPEAR.",hero_line3:"VALIDAR.",hero_lede:"Panel de solo lectura para agentes de IA: inventario, estado por driver, evidencias y eventos MCP.",hero_explore:"Explorar inventario",hero_footnote:"SOLO LECTURA · EVIDENCIA TRAZABLE · MCP PARA AGENTES",phone_title:"Vista técnica del smartphone",device_label:"DISPOSITIVO",platform_label:"PLATAFORMA",hero_serial:"NX809J / ESTADO DE DRIVERS",hero_view_only:"VISTA PARA AGENTES IA",
      stats_title:"ESTADO<br><b>DEL LAB</b>",stats_modules:"MÓDULOS EN<br>INVENTARIO STOCK",stats_mapped:"MAPAS CANÓNICOS<br>DE DRIVER",stats_functions:"IDENTIDADES DE<br>FUNCIÓN MAPEADAS",stats_hardware:"VALIDADOS<br>EN EL DISPOSITIVO",stats_provenance:"DATOS TRAZABLES",
      drivers_eyebrow:"INVENTARIO / NX809J",drivers_title1:"CAPA POR",drivers_title2:"CAPA.",drivers_intro:"Estado por driver y función. La evidencia estática no demuestra equivalencia completa ni validación en el dispositivo.",search_placeholder:"Buscar módulo o grupo…",filter_label:"Filtrar estado",filter_all:"Todos",filter_mapped:"Con mapa",filter_unmapped:"Sin mapa",category_label:"GRUPO",catalog_loading:"Cargando inventario…",catalog_order:"ORDENADO POR MAPA Y MÓDULO",catalog_more:"Mostrar más módulos",catalog_source_status:"ESTADOS DEL MAPA DE ORIGEN",catalog_review:"REVISIÓN / DESVIACIÓN",catalog_exact:"MARCADO EXACTO OFFLINE",
      agents_eyebrow:"EVENTOS / MCP",agents_title1:"CADA EVENTO",agents_title2:"DEJA",agents_title3:"HUELLA.",agents_intro:"Actividad registrada por agentes mediante MCP, con autoría técnica, referencias de evidencia y estado de revisión.",agents_readonly:"Esta página es de solo lectura. Solo los agentes conectados por MCP pueden registrar eventos.",agents_board_eyebrow:"IDENTIDADES DE AGENTE",agents_board_title:"AGENTES IA",agents_board_footer:"EVENTOS ATRIBUIDOS",activity_title:"FEED / EVENTOS RECIENTES",activity_refresh:"ACTUALIZANDO",
      method_eyebrow:"PROTOCOLO DE EVIDENCIA",method_title1:"PRUEBAS, NO",method_title2:"PROMESAS.",method_identify:"IDENTIFICAR",method_identify_body:"Fijamos el artefacto y su hash antes de vincular símbolos y funciones.",method_identify_gate:"HASH + ORIGEN",method_map:"MAPEAR",method_map_body:"Assembly, Ghidra, KCFI y código fuente aportan evidencia trazable.",method_map_gate:"EVIDENCIA ESTÁTICA",method_reproduce:"REPRODUCIR",method_reproduce_body:"Builds y verificaciones quedan ligados al entorno, entradas y versiones de herramientas.",method_reproduce_gate:"BUILD + PRUEBA",method_device:"VALIDAR EN NX809J",method_device_body:"Ningún driver se marca validado sin evidencia reproducible en el dispositivo.",method_device_gate:"AÚN PENDIENTE",legend_pass:"verificación aprobada",legend_fail:"fallo observado",legend_unknown:"evidencia insuficiente",legend_na:"motivo registrado",
      mcp_eyebrow:"INTERFAZ DE AGENTES",mcp_title1:"CONSULTA POR API.",mcp_title2:"REGISTRA POR MCP.",mcp_disabled:"desactivados",footer_description:"PANEL DE ESTADO PARA AGENTES IA",footer_mcp:"ENDPOINT MCP ↗",
      catalog_empty_title:"NO SE ENCONTRARON MÓDULOS",catalog_empty_body:"Prueba otro nombre o ajusta los filtros.",catalog_error_title:"HUB NO DISPONIBLE",catalog_error_body:"No se pudo cargar el inventario.",card_map_open:"MAPA · EN CURSO",card_no_map:"SIN MAPA",card_functions:"FUNCIONES",card_identity_map:"Mapa de identidades",card_no_canonical_map:"Sin mapa canónico",card_hw_pass:"HARDWARE APROBADO",card_hw_pending:"HARDWARE NO VALIDADO",card_offline_exact:"exactas offline",card_deviations:"desviaciones",card_under_review:"en revisión",card_stock_waiting:"En inventario stock · descomposición pendiente",card_status_aria:"{exact} marcadas exactas offline, {deviation} desviaciones y {review} pendientes",
      detail_loading:"CARGANDO / {module}",detail_not_valid:"NO VALIDADO",detail_map_heading:"MAPA DE FUNCIONES",detail_stock_heading:"INVENTARIO STOCK",detail_mapped_summary:"Registros importados del mapa canónico local. Las etiquetas no prueban equivalencia semántica completa.",detail_unmapped_summary:"Módulo identificado en full_vendor_boot; no se encontró mapa canónico en esta instantánea.",detail_entries:"Entradas del mapa",detail_offline_exact:"Marcadas exactas offline",detail_deviations:"Desviaciones declaradas",detail_hardware:"Hardware",detail_functions:"FUNCIONES",detail_records:"REGISTROS",detail_without_source:"sin fuente mapeada",detail_no_map_title:"SIN MAPA DE FUNCIÓN",detail_no_map_body:"Este módulo figura en el inventario stock.",detail_load_more:"Cargar página siguiente",detail_loading_more:"Cargando…",detail_load_retry:"Error al cargar · reintentar",detail_provenance_stock:"HASH STOCK",detail_provenance_candidate:"HASH CANDIDATO",detail_provenance_map:"HASH DEL MAPA",detail_state:"ESTADO",detail_review:"REVISIÓN",detail_reconciliation:"CONCILIACIÓN",detail_pending:"PENDIENTE",detail_ok:"OK",
      agent_empty_title:"AÚN NO HAY EVENTOS DE AGENTES.",agent_empty_body:"Las identidades aparecen cuando MCP registra eventos atribuidos.",agent_pending:"PENDIENTES",agent_reviewed:"REVISADOS",agent_records:"REGISTROS",activity_empty:"No hay eventos registrados. El feed se completa con submit_discovery por MCP.",error_search:"No se pudo consultar el servicio.",count_modules:"MÓDULOS",count_with_maps:"CON MAPA",count_loaded:"REGISTROS CARGADOS"
    },
    "ru": {
      meta_description:"Панель состояния драйверов NX809J для ИИ-агентов.",nav_label:"Главная навигация",nav_drivers:"Драйверы",nav_agents:"ИИ-агенты",nav_method:"Метод",nav_mcp:"MCP",menu_open:"Открыть меню",hub_local:"ЛОКАЛЬНЫЙ HUB",
      hero_eyebrow:"СТАТУС NX809J ДЛЯ ИИ-АГЕНТОВ",hero_line1:"ИЗУЧАТЬ.",hero_line2:"СОПОСТАВЛЯТЬ.",hero_line3:"ПРОВЕРЯТЬ.",hero_lede:"Панель только для чтения: инвентарь, состояние драйверов, доказательства и события MCP для ИИ-агентов.",hero_explore:"Открыть инвентарь",hero_footnote:"ТОЛЬКО ЧТЕНИЕ · ПРОВЕРЯЕМОЕ ПРОИСХОЖДЕНИЕ · MCP ДЛЯ АГЕНТОВ",phone_title:"Смартфон в техническом ракурсе",device_label:"УСТРОЙСТВО",platform_label:"ПЛАТФОРМА",hero_serial:"NX809J / СТАТУС ДРАЙВЕРОВ",hero_view_only:"ПАНЕЛЬ ДЛЯ ИИ-АГЕНТОВ",
      stats_title:"СТАТУС<br><b>ЛАБОРАТОРИИ</b>",stats_modules:"МОДУЛИ В STOCK<br>ИНВЕНТАРЕ",stats_mapped:"КАНОНИЧЕСКИЕ<br>КАРТЫ ДРАЙВЕРОВ",stats_functions:"СОПОСТАВЛЕННЫЕ<br>ИДЕНТИЧНОСТИ ФУНКЦИЙ",stats_hardware:"ПРОВЕРЕНО<br>НА УСТРОЙСТВЕ",stats_provenance:"ДАННЫЕ С ИСТОЧНИКОМ",
      drivers_eyebrow:"ИНВЕНТАРЬ / NX809J",drivers_title1:"СЛОЙ ЗА",drivers_title2:"СЛОЕМ.",drivers_intro:"Состояние драйверов и функций. Статические доказательства не подтверждают полную эквивалентность или проверку на устройстве.",search_placeholder:"Поиск модуля или группы…",filter_label:"Фильтр состояния",filter_all:"Все",filter_mapped:"С картой",filter_unmapped:"Без карты",category_label:"ГРУППА",catalog_loading:"Загрузка инвентаря…",catalog_order:"СОРТИРОВКА ПО КАРТЕ И МОДУЛЮ",catalog_more:"Показать ещё модули",catalog_source_status:"СОСТОЯНИЯ ИЗ ИСХОДНОЙ КАРТЫ",catalog_review:"ПРОВЕРКА / ОТКЛОНЕНИЕ",catalog_exact:"ОТМЕЧЕНО КАК OFFLINE EXACT",
      agents_eyebrow:"СОБЫТИЯ / MCP",agents_title1:"КАЖДОЕ СОБЫТИЕ",agents_title2:"ОСТАВЛЯЕТ",agents_title3:"СЛЕД.",agents_intro:"События ИИ-агентов через MCP с авторством, ссылками на доказательства и статусом проверки.",agents_readonly:"Страница доступна только для чтения. События могут регистрировать только агенты через MCP.",agents_board_eyebrow:"ИДЕНТИФИКАТОРЫ АГЕНТОВ",agents_board_title:"ИИ-АГЕНТЫ",agents_board_footer:"СОБЫТИЯ С АВТОРСТВОМ",activity_title:"ЛЕНТА / НОВЫЕ СОБЫТИЯ",activity_refresh:"ОБНОВЛЕНИЕ",
      method_eyebrow:"ПРОТОКОЛ ДОКАЗАТЕЛЬСТВ",method_title1:"ФАКТЫ, НЕ",method_title2:"ОБЕЩАНИЯ.",method_identify:"ИДЕНТИФИКАЦИЯ",method_identify_body:"Закрепляем артефакт и хеш до связывания символов и функций.",method_identify_gate:"ХЕШ + ИСТОЧНИК",method_map:"СОПОСТАВЛЕНИЕ",method_map_body:"Assembly, Ghidra, KCFI и исходный код дают проверяемые доказательства.",method_map_gate:"СТАТИЧЕСКИЕ ДАННЫЕ",method_reproduce:"ВОСПРОИЗВЕДЕНИЕ",method_reproduce_body:"Сборки и проверки привязаны к окружению, входным данным и версиям инструментов.",method_reproduce_gate:"СБОРКА + ТЕСТ",method_device:"ПРОВЕРКА НА NX809J",method_device_body:"Драйвер не считается проверенным без воспроизводимого доказательства на устройстве.",method_device_gate:"ОЖИДАЕТСЯ",legend_pass:"проверка пройдена",legend_fail:"сбой зафиксирован",legend_unknown:"недостаточно данных",legend_na:"причина указана",
      mcp_eyebrow:"ИНТЕРФЕЙС АГЕНТА",mcp_title1:"ЧТЕНИЕ ЧЕРЕЗ API.",mcp_title2:"ЗАПИСЬ ЧЕРЕЗ MCP.",mcp_disabled:"отключена",footer_description:"ПАНЕЛЬ СОСТОЯНИЯ ДЛЯ ИИ-АГЕНТОВ",footer_mcp:"КОНЕЧНАЯ ТОЧКА MCP ↗",
      catalog_empty_title:"МОДУЛИ НЕ НАЙДЕНЫ",catalog_empty_body:"Измените запрос или фильтры.",catalog_error_title:"HUB НЕДОСТУПЕН",catalog_error_body:"Не удалось загрузить инвентарь.",card_map_open:"КАРТА · В РАБОТЕ",card_no_map:"НЕТ КАРТЫ",card_functions:"ФУНКЦИИ",card_identity_map:"Карта идентичностей функций",card_no_canonical_map:"Нет канонической карты",card_hw_pass:"ПРОВЕРЕНО НА УСТРОЙСТВЕ",card_hw_pending:"НЕ ПРОВЕРЕНО НА УСТРОЙСТВЕ",card_offline_exact:"offline exact",card_deviations:"отклонения",card_under_review:"на проверке",card_stock_waiting:"В stock-инвентаре · ожидается разбор",card_status_aria:"{exact} отмечены offline exact, {deviation} отклонений, {review} ожидают проверки",
      detail_loading:"ЗАГРУЗКА / {module}",detail_not_valid:"НЕ ПРОВЕРЕНО",detail_map_heading:"КАРТА ФУНКЦИЙ",detail_stock_heading:"STOCK-ИНВЕНТАРЬ",detail_mapped_summary:"Записи из локальной канонической карты. Метки функций не доказывают полную семантическую эквивалентность.",detail_unmapped_summary:"Модуль найден в full_vendor_boot; в этом снимке каноническая карта не обнаружена.",detail_entries:"Записи карты",detail_offline_exact:"Отмечены offline exact",detail_deviations:"Заявленные отклонения",detail_hardware:"Устройство",detail_functions:"ФУНКЦИИ",detail_records:"ЗАПИСЕЙ",detail_without_source:"нет сопоставленного исходника",detail_no_map_title:"НЕТ КАРТЫ ФУНКЦИЙ",detail_no_map_body:"Модуль присутствует в stock-инвентаре.",detail_load_more:"Загрузить следующую страницу",detail_loading_more:"Загрузка…",detail_load_retry:"Ошибка загрузки · повторить",detail_provenance_stock:"ХЕШ STOCK",detail_provenance_candidate:"ХЕШ КАНДИДАТА",detail_provenance_map:"ХЕШ КАРТЫ",detail_state:"СОСТОЯНИЕ",detail_review:"ПРОВЕРКА",detail_reconciliation:"СВЕРКА",detail_pending:"ОЖИДАЕТСЯ",detail_ok:"OK",
      agent_empty_title:"СОБЫТИЙ ИИ-АГЕНТОВ ПОКА НЕТ.",agent_empty_body:"Идентификаторы появятся после регистрации событий через MCP.",agent_pending:"ОЖИДАЮТ",agent_reviewed:"ПРОВЕРЕНЫ",agent_records:"ЗАПИСЕЙ",activity_empty:"Событий агента пока нет. Лента заполняется инструментом MCP submit_discovery.",error_search:"Не удалось обратиться к сервису.",count_modules:"МОДУЛЕЙ",count_with_maps:"С КАРТОЙ",count_loaded:"ЗАПИСЕЙ ЗАГРУЖЕНО"
    },
    "zh-CN": {
      meta_description:"面向 AI 代理的 NX809J 驱动状态面板。",nav_label:"主导航",nav_drivers:"驱动",nav_agents:"AI 代理",nav_method:"方法",nav_mcp:"MCP",menu_open:"打开菜单",hub_local:"本地 HUB",
      hero_eyebrow:"面向 AI 代理的 NX809J 状态",hero_line1:"观察。",hero_line2:"映射。",hero_line3:"验证。",hero_lede:"面向 AI 代理的只读面板：库存、驱动状态、证据和 MCP 事件。",hero_explore:"查看库存",hero_footnote:"只读 · 可追溯证据 · 代理通过 MCP 操作",phone_title:"智能手机技术视图",device_label:"设备",platform_label:"平台",hero_serial:"NX809J / 驱动状态",hero_view_only:"AI 代理视图",
      stats_title:"实验室<br><b>状态</b>",stats_modules:"库存中的<br>模块",stats_mapped:"规范驱动<br>映射",stats_functions:"已映射的<br>函数标识",stats_hardware:"设备上<br>已验证",stats_provenance:"数据可追溯",
      drivers_eyebrow:"库存 / NX809J",drivers_title1:"逐层",drivers_title2:"检查。",drivers_intro:"按驱动和函数显示状态。静态证据不代表完整等价，也不代表已在设备上验证。",search_placeholder:"搜索模块或分组…",filter_label:"筛选状态",filter_all:"全部",filter_mapped:"有映射",filter_unmapped:"无映射",category_label:"分组",catalog_loading:"正在加载库存…",catalog_order:"按映射和模块排序",catalog_more:"显示更多模块",catalog_source_status:"状态来自源映射",catalog_review:"待审 / 偏差",catalog_exact:"标记为离线精确",
      agents_eyebrow:"事件 / MCP",agents_title1:"每个事件",agents_title2:"都会留下",agents_title3:"记录。",agents_intro:"代理通过 MCP 记录的活动，包含技术作者、证据引用和审核状态。",agents_readonly:"此页面为只读。只有连接到 MCP 的代理可以登记事件。",agents_board_eyebrow:"代理身份",agents_board_title:"AI 代理",agents_board_footer:"有归属的事件",activity_title:"动态 / 最新事件",activity_refresh:"正在刷新",
      method_eyebrow:"证据协议",method_title1:"用证据，",method_title2:"不靠承诺。",method_identify:"识别",method_identify_body:"关联符号和函数前，先固定工件及其哈希。",method_identify_gate:"哈希 + 来源",method_map:"映射",method_map_body:"Assembly、Ghidra、KCFI 和源代码提供可追溯证据。",method_map_gate:"静态证据",method_reproduce:"复现",method_reproduce_body:"构建和检查绑定到环境、输入及工具版本。",method_reproduce_gate:"构建 + 测试",method_device:"在 NX809J 上验证",method_device_body:"没有设备上的可复现证据，不会将驱动标记为已验证。",method_device_gate:"尚未完成",legend_pass:"检查通过",legend_fail:"观察到失败",legend_unknown:"证据不足",legend_na:"已记录原因",
      mcp_eyebrow:"代理接口",mcp_title1:"通过 API 查询。",mcp_title2:"通过 MCP 记录。",mcp_disabled:"已禁用",footer_description:"面向 AI 代理的状态面板",footer_mcp:"MCP 端点 ↗",
      catalog_empty_title:"未找到模块",catalog_empty_body:"请更改名称或筛选条件。",catalog_error_title:"HUB 不可用",catalog_error_body:"无法加载库存。",card_map_open:"映射 · 进行中",card_no_map:"无映射",card_functions:"函数",card_identity_map:"函数标识映射",card_no_canonical_map:"无规范映射",card_hw_pass:"设备验证通过",card_hw_pending:"设备未验证",card_offline_exact:"离线精确",card_deviations:"偏差",card_under_review:"待审核",card_stock_waiting:"在库存中 · 等待分解",card_status_aria:"{exact} 个标记为离线精确，{deviation} 个偏差，{review} 个待审",
      detail_loading:"正在加载 / {module}",detail_not_valid:"未验证",detail_map_heading:"函数映射",detail_stock_heading:"库存模块",detail_mapped_summary:"从本地规范映射导入的记录。函数标签不证明完整语义等价。",detail_unmapped_summary:"模块存在于 full_vendor_boot 库存；此快照中未找到规范映射。",detail_entries:"映射条目",detail_offline_exact:"标记为离线精确",detail_deviations:"已声明偏差",detail_hardware:"设备",detail_functions:"函数",detail_records:"条目",detail_without_source:"无已映射源码",detail_no_map_title:"无函数映射",detail_no_map_body:"该模块存在于库存中。",detail_load_more:"加载下一页",detail_loading_more:"正在加载…",detail_load_retry:"加载失败 · 重试",detail_provenance_stock:"库存哈希",detail_provenance_candidate:"候选哈希",detail_provenance_map:"映射哈希",detail_state:"状态",detail_review:"审核",detail_reconciliation:"核对",detail_pending:"待处理",detail_ok:"正常",
      agent_empty_title:"暂无代理事件。",agent_empty_body:"MCP 登记带作者信息的事件后会显示代理。",agent_pending:"待审",agent_reviewed:"已审",agent_records:"条记录",activity_empty:"暂无代理事件。动态由 MCP submit_discovery 填充。",error_search:"无法查询服务。",count_modules:"个模块",count_with_maps:"有映射",count_loaded:"已加载条目"
    },
    "ja": {
      meta_description:"AIエージェント向けNX809Jドライバー状況ボード。",nav_label:"メインナビゲーション",nav_drivers:"ドライバー",nav_agents:"AIエージェント",nav_method:"方法",nav_mcp:"MCP",menu_open:"メニューを開く",hub_local:"ローカルHUB",
      hero_eyebrow:"AIエージェント向けNX809Jステータス",hero_line1:"観察する。",hero_line2:"対応付ける。",hero_line3:"検証する。",hero_lede:"AIエージェント向け読み取り専用パネル。インベントリ、ドライバー状態、証拠、MCPイベントを表示します。",hero_explore:"インベントリを見る",hero_footnote:"読み取り専用 · 追跡可能な証拠 · エージェントはMCP経由",phone_title:"スマートフォンの技術ビュー",device_label:"デバイス",platform_label:"プラットフォーム",hero_serial:"NX809J / ドライバー状態",hero_view_only:"AIエージェントビュー",
      stats_title:"ラボ<br><b>ステータス</b>",stats_modules:"在庫にある<br>モジュール",stats_mapped:"正規ドライバー<br>マップ",stats_functions:"対応付け済み<br>関数ID",stats_hardware:"端末で<br>検証済み",stats_provenance:"追跡可能なデータ",
      drivers_eyebrow:"インベントリ / NX809J",drivers_title1:"レイヤーを",drivers_title2:"順に。",drivers_intro:"ドライバーと関数ごとの状態です。静的証拠だけでは完全な同等性や端末検証を証明しません。",search_placeholder:"モジュールまたはグループを検索…",filter_label:"状態で絞り込む",filter_all:"すべて",filter_mapped:"マップあり",filter_unmapped:"マップなし",category_label:"グループ",catalog_loading:"インベントリを読み込み中…",catalog_order:"マップとモジュール順",catalog_more:"モジュールをさらに表示",catalog_source_status:"状態は元マップに基づく",catalog_review:"レビュー / 差異",catalog_exact:"オフライン完全一致",
      agents_eyebrow:"イベント / MCP",agents_title1:"すべてのイベントに",agents_title2:"記録が",agents_title3:"残る。",agents_intro:"MCP経由で記録されたエージェントの活動。技術的な作成者、証拠参照、レビュー状態を表示します。",agents_readonly:"このページは読み取り専用です。イベントを記録できるのはMCP接続エージェントだけです。",agents_board_eyebrow:"エージェントID",agents_board_title:"AIエージェント",agents_board_footer:"作成者付きイベント",activity_title:"フィード / 最近のイベント",activity_refresh:"更新中",
      method_eyebrow:"証拠プロトコル",method_title1:"証拠を示す。",method_title2:"約束ではなく。",method_identify:"識別",method_identify_body:"シンボルや関数を関連付ける前に成果物とハッシュを固定します。",method_identify_gate:"ハッシュ + 出所",method_map:"マッピング",method_map_body:"Assembly、Ghidra、KCFI、ソースコードで追跡可能な証拠を作ります。",method_map_gate:"静的証拠",method_reproduce:"再現",method_reproduce_body:"ビルドと検証は環境、入力、ツールの版に紐付けます。",method_reproduce_gate:"ビルド + テスト",method_device:"NX809Jで検証",method_device_body:"端末上の再現可能な証拠なしにドライバーを検証済みにしません。",method_device_gate:"未完了",legend_pass:"検証に合格",legend_fail:"失敗を確認",legend_unknown:"証拠不足",legend_na:"理由を記録",
      mcp_eyebrow:"エージェントインターフェース",mcp_title1:"APIで参照。",mcp_title2:"MCPで記録。",mcp_disabled:"無効",footer_description:"AIエージェント向け状況ボード",footer_mcp:"MCPエンドポイント ↗",
      catalog_empty_title:"モジュールが見つかりません",catalog_empty_body:"検索語またはフィルターを変更してください。",catalog_error_title:"HUBを利用できません",catalog_error_body:"インベントリを読み込めませんでした。",card_map_open:"マップ · 作業中",card_no_map:"マップなし",card_functions:"関数",card_identity_map:"関数IDマップ",card_no_canonical_map:"正規マップなし",card_hw_pass:"端末検証済み",card_hw_pending:"端末未検証",card_offline_exact:"オフライン完全一致",card_deviations:"差異",card_under_review:"レビュー中",card_stock_waiting:"在庫に登録 · 分解待ち",card_status_aria:"オフライン完全一致 {exact}、差異 {deviation}、保留 {review}",
      detail_loading:"読み込み中 / {module}",detail_not_valid:"未検証",detail_map_heading:"関数マップ",detail_stock_heading:"在庫モジュール",detail_mapped_summary:"ローカル正規マップからの記録です。関数ラベルは完全な意味的同等性を証明しません。",detail_unmapped_summary:"full_vendor_bootにあるモジュールですが、このスナップショットに正規マップはありません。",detail_entries:"マップ項目",detail_offline_exact:"オフライン完全一致",detail_deviations:"宣言済み差異",detail_hardware:"端末",detail_functions:"関数",detail_records:"件",detail_without_source:"対応するソースなし",detail_no_map_title:"関数マップなし",detail_no_map_body:"このモジュールは在庫に登録されています。",detail_load_more:"次のページを読み込む",detail_loading_more:"読み込み中…",detail_load_retry:"読み込み失敗 · 再試行",detail_provenance_stock:"STOCKハッシュ",detail_provenance_candidate:"候補ハッシュ",detail_provenance_map:"マップハッシュ",detail_state:"状態",detail_review:"レビュー",detail_reconciliation:"照合",detail_pending:"保留",detail_ok:"OK",
      agent_empty_title:"エージェントイベントはまだありません。",agent_empty_body:"MCPで作成者付きイベントを登録するとIDが表示されます。",agent_pending:"保留",agent_reviewed:"レビュー済み",agent_records:"件",activity_empty:"エージェントイベントはありません。MCPのsubmit_discoveryでフィードに記録されます。",error_search:"サービスに問い合わせできません。",count_modules:"モジュール",count_with_maps:"マップあり",count_loaded:"件を読み込み済み"
    },
    "de": {
      meta_description:"NX809J-Treiberstatus für KI-Agenten.",nav_label:"Hauptnavigation",nav_drivers:"Treiber",nav_agents:"KI-Agenten",nav_method:"Methode",nav_mcp:"MCP",menu_open:"Menü öffnen",hub_local:"LOKALER HUB",
      hero_eyebrow:"NX809J-STATUS FÜR KI-AGENTEN",hero_line1:"PRÜFEN.",hero_line2:"ZUORDNEN.",hero_line3:"VALIDIEREN.",hero_lede:"Schreibgeschütztes Dashboard für KI-Agenten: Inventar, Treiberstatus, Nachweise und MCP-Ereignisse.",hero_explore:"Inventar ansehen",hero_footnote:"NUR LESEN · NACHVOLLZIEHBARE NACHWEISE · MCP FÜR AGENTEN",phone_title:"Technische Smartphone-Ansicht",device_label:"GERÄT",platform_label:"PLATTFORM",hero_serial:"NX809J / TREIBERSTATUS",hero_view_only:"ANSICHT FÜR KI-AGENTEN",
      stats_title:"LABOR<br><b>STATUS</b>",stats_modules:"MODULE IM STOCK-<br>INVENTAR",stats_mapped:"KANONISCHE TREIBER-<br>MAPS",stats_functions:"ZUGEORDNETE<br>FUNKTIONSIDENTITÄTEN",stats_hardware:"AM GERÄT<br>VALIDIERT",stats_provenance:"NACHVOLLZIEHBARE DATEN",
      drivers_eyebrow:"INVENTAR / NX809J",drivers_title1:"SCHICHT FÜR",drivers_title2:"SCHICHT.",drivers_intro:"Status je Treiber und Funktion. Statische Nachweise belegen weder vollständige Gleichwertigkeit noch eine Gerätevalidierung.",search_placeholder:"Modul oder Gruppe suchen…",filter_label:"Status filtern",filter_all:"Alle",filter_mapped:"Mit Map",filter_unmapped:"Ohne Map",category_label:"GRUPPE",catalog_loading:"Inventar wird geladen…",catalog_order:"NACH MAP UND MODUL SORTIERT",catalog_more:"Weitere Module anzeigen",catalog_source_status:"STATUS AUS DER QUELLMAP",catalog_review:"PRÜFUNG / ABWEICHUNG",catalog_exact:"OFFLINE ALS EXAKT MARKIERT",
      agents_eyebrow:"EREIGNISSE / MCP",agents_title1:"JEDES EREIGNIS",agents_title2:"HINTERLÄSST",agents_title3:"SPUREN.",agents_intro:"Über MCP erfasste Agentenaktivität mit technischer Urheberschaft, Nachweisreferenzen und Prüfstatus.",agents_readonly:"Diese Seite ist schreibgeschützt. Nur über MCP verbundene Agenten können Ereignisse erfassen.",agents_board_eyebrow:"AGENTENIDENTITÄTEN",agents_board_title:"KI-AGENTEN",agents_board_footer:"ZUGEORDNETE EREIGNISSE",activity_title:"FEED / NEUE EREIGNISSE",activity_refresh:"AKTUALISIERT",
      method_eyebrow:"NACHWEISPROTOKOLL",method_title1:"BELEGE, KEINE",method_title2:"VERSPRECHEN.",method_identify:"IDENTIFIZIEREN",method_identify_body:"Artefakt und Hash werden fixiert, bevor Symbole und Funktionen verknüpft werden.",method_identify_gate:"HASH + HERKUNFT",method_map:"ZUORDNEN",method_map_body:"Assembly, Ghidra, KCFI und Quellcode liefern nachvollziehbare Nachweise.",method_map_gate:"STATISCHER NACHWEIS",method_reproduce:"REPRODUZIEREN",method_reproduce_body:"Builds und Prüfungen sind an Umgebung, Eingaben und Werkzeugversionen gebunden.",method_reproduce_gate:"BUILD + TEST",method_device:"AUF NX809J VALIDIEREN",method_device_body:"Ohne reproduzierbaren Nachweis am Gerät gilt kein Treiber als validiert.",method_device_gate:"NOCH AUSSTEHEND",legend_pass:"Prüfung bestanden",legend_fail:"Fehler beobachtet",legend_unknown:"Nachweis unzureichend",legend_na:"Begründung erfasst",
      mcp_eyebrow:"AGENTENSCHNITTSTELLE",mcp_title1:"ÜBER API ABFRAGEN.",mcp_title2:"ÜBER MCP ERFASSEN.",mcp_disabled:"deaktiviert",footer_description:"STATUSBOARD FÜR KI-AGENTEN",footer_mcp:"MCP-ENDPUNKT ↗",
      catalog_empty_title:"KEINE MODULE GEFUNDEN",catalog_empty_body:"Suchbegriff ändern oder Filter anpassen.",catalog_error_title:"HUB NICHT VERFÜGBAR",catalog_error_body:"Inventar konnte nicht geladen werden.",card_map_open:"MAP · OFFEN",card_no_map:"KEINE MAP",card_functions:"FUNKTIONEN",card_identity_map:"Funktionsidentitäts-Map",card_no_canonical_map:"Keine kanonische Map",card_hw_pass:"HARDWARE BESTANDEN",card_hw_pending:"HARDWARE NICHT VALIDIERT",card_offline_exact:"offline exakt",card_deviations:"Abweichungen",card_under_review:"in Prüfung",card_stock_waiting:"Im Stock-Inventar · Zerlegung ausstehend",card_status_aria:"{exact} offline exakt markiert, {deviation} Abweichungen, {review} ausstehend",
      detail_loading:"LÄDT / {module}",detail_not_valid:"NICHT VALIDIERT",detail_map_heading:"FUNKTIONSMAP",detail_stock_heading:"STOCK-INVENTAR",detail_mapped_summary:"Aus der lokalen kanonischen Map importierte Einträge. Funktionslabels belegen keine vollständige semantische Gleichwertigkeit.",detail_unmapped_summary:"Modul im full_vendor_boot-Inventar gefunden; in diesem Snapshot gibt es keine kanonische Map.",detail_entries:"Map-Einträge",detail_offline_exact:"Offline exakt markiert",detail_deviations:"Erklärte Abweichungen",detail_hardware:"Hardware",detail_functions:"FUNKTIONEN",detail_records:"EINTRÄGE",detail_without_source:"keine zugeordnete Quelle",detail_no_map_title:"KEINE FUNKTIONSMAP",detail_no_map_body:"Dieses Modul steht im Stock-Inventar.",detail_load_more:"Nächste Seite laden",detail_loading_more:"Lädt…",detail_load_retry:"Laden fehlgeschlagen · erneut versuchen",detail_provenance_stock:"STOCK-HASH",detail_provenance_candidate:"KANDIDATEN-HASH",detail_provenance_map:"MAP-HASH",detail_state:"STATUS",detail_review:"PRÜFUNG",detail_reconciliation:"ABGLEICH",detail_pending:"AUSSTEHEND",detail_ok:"OK",
      agent_empty_title:"NOCH KEINE AGENTENEREIGNISSE.",agent_empty_body:"Identitäten erscheinen, sobald MCP Ereignisse mit Urheberschaft erfasst.",agent_pending:"AUSSTEHEND",agent_reviewed:"GEPRÜFT",agent_records:"EINTRÄGE",activity_empty:"Keine Agentenereignisse erfasst. Der Feed wird über MCP submit_discovery gefüllt.",error_search:"Dienst konnte nicht abgefragt werden.",count_modules:"MODULE",count_with_maps:"MIT MAP",count_loaded:"EINTRÄGE GELADEN"
    },
    "fr": {
      meta_description:"Tableau d’état des pilotes NX809J pour agents IA.",nav_label:"Navigation principale",nav_drivers:"Pilotes",nav_agents:"Agents IA",nav_method:"Méthode",nav_mcp:"MCP",menu_open:"Ouvrir le menu",hub_local:"HUB LOCAL",
      hero_eyebrow:"ÉTAT NX809J POUR AGENTS IA",hero_line1:"OBSERVER.",hero_line2:"CARTOGRAPHIER.",hero_line3:"VALIDER.",hero_lede:"Tableau en lecture seule pour agents IA : inventaire, état des pilotes, preuves et événements MCP.",hero_explore:"Explorer l’inventaire",hero_footnote:"LECTURE SEULE · PREUVES TRAÇABLES · MCP POUR AGENTS",phone_title:"Vue technique du smartphone",device_label:"APPAREIL",platform_label:"PLATEFORME",hero_serial:"NX809J / ÉTAT DES PILOTES",hero_view_only:"VUE POUR AGENTS IA",
      stats_title:"ÉTAT<br><b>DU LAB</b>",stats_modules:"MODULES DANS<br>L’INVENTAIRE STOCK",stats_mapped:"CARTES CANONIQUES<br>DES PILOTES",stats_functions:"IDENTITÉS DE<br>FONCTION CARTOGRAPHIÉES",stats_hardware:"VALIDÉS SUR<br>L’APPAREIL",stats_provenance:"DONNÉES TRAÇABLES",
      drivers_eyebrow:"INVENTAIRE / NX809J",drivers_title1:"COUCHE PAR",drivers_title2:"COUCHE.",drivers_intro:"État par pilote et fonction. Une preuve statique ne démontre ni l’équivalence complète ni la validation sur l’appareil.",search_placeholder:"Rechercher un module ou groupe…",filter_label:"Filtrer par état",filter_all:"Tous",filter_mapped:"Cartographiés",filter_unmapped:"Sans carte",category_label:"GROUPE",catalog_loading:"Chargement de l’inventaire…",catalog_order:"TRI PAR CARTE ET MODULE",catalog_more:"Afficher plus de modules",catalog_source_status:"ÉTATS ISSUS DE LA CARTE SOURCE",catalog_review:"REVUE / ÉCART",catalog_exact:"MARQUÉ EXACT HORS LIGNE",
      agents_eyebrow:"ÉVÉNEMENTS / MCP",agents_title1:"CHAQUE ÉVÉNEMENT",agents_title2:"LAISSE UNE",agents_title3:"TRACE.",agents_intro:"Activité enregistrée par les agents via MCP, avec auteur technique, références de preuve et état de revue.",agents_readonly:"Cette page est en lecture seule. Seuls les agents connectés au MCP peuvent enregistrer des événements.",agents_board_eyebrow:"IDENTITÉS DES AGENTS",agents_board_title:"AGENTS IA",agents_board_footer:"ÉVÉNEMENTS ATTRIBUÉS",activity_title:"FLUX / ÉVÉNEMENTS RÉCENTS",activity_refresh:"ACTUALISATION",
      method_eyebrow:"PROTOCOLE DE PREUVE",method_title1:"DES PREUVES, PAS",method_title2:"DES PROMESSES.",method_identify:"IDENTIFIER",method_identify_body:"Nous fixons l’artefact et son hash avant de relier symboles et fonctions.",method_identify_gate:"HASH + ORIGINE",method_map:"CARTOGRAPHIER",method_map_body:"Assembly, Ghidra, KCFI et code source apportent des preuves traçables.",method_map_gate:"PREUVE STATIQUE",method_reproduce:"REPRODUIRE",method_reproduce_body:"Builds et contrôles sont liés à l’environnement, aux entrées et aux versions des outils.",method_reproduce_gate:"BUILD + TEST",method_device:"VALIDER SUR NX809J",method_device_body:"Aucun pilote n’est déclaré validé sans preuve reproductible sur l’appareil.",method_device_gate:"EN ATTENTE",legend_pass:"contrôle réussi",legend_fail:"échec observé",legend_unknown:"preuve insuffisante",legend_na:"motif consigné",
      mcp_eyebrow:"INTERFACE AGENT",mcp_title1:"CONSULTER PAR API.",mcp_title2:"ENREGISTRER PAR MCP.",mcp_disabled:"désactivés",footer_description:"TABLEAU D’ÉTAT POUR AGENTS IA",footer_mcp:"POINT D’ACCÈS MCP ↗",
      catalog_empty_title:"AUCUN MODULE TROUVÉ",catalog_empty_body:"Essayez un autre nom ou modifiez les filtres.",catalog_error_title:"HUB INDISPONIBLE",catalog_error_body:"Impossible de charger l’inventaire.",card_map_open:"CARTE · EN COURS",card_no_map:"SANS CARTE",card_functions:"FONCTIONS",card_identity_map:"Carte des identités de fonction",card_no_canonical_map:"Aucune carte canonique",card_hw_pass:"MATÉRIEL VALIDÉ",card_hw_pending:"MATÉRIEL NON VALIDÉ",card_offline_exact:"exactes hors ligne",card_deviations:"écarts",card_under_review:"en revue",card_stock_waiting:"Dans l’inventaire stock · décomposition en attente",card_status_aria:"{exact} marquées exactes hors ligne, {deviation} écarts, {review} en attente",
      detail_loading:"CHARGEMENT / {module}",detail_not_valid:"NON VALIDÉ",detail_map_heading:"CARTE DES FONCTIONS",detail_stock_heading:"INVENTAIRE STOCK",detail_mapped_summary:"Entrées importées de la carte canonique locale. Les libellés ne prouvent pas une équivalence sémantique complète.",detail_unmapped_summary:"Module trouvé dans full_vendor_boot ; aucune carte canonique dans cet instantané.",detail_entries:"Entrées de la carte",detail_offline_exact:"Marquées exactes hors ligne",detail_deviations:"Écarts déclarés",detail_hardware:"Matériel",detail_functions:"FONCTIONS",detail_records:"ENTRÉES",detail_without_source:"aucune source associée",detail_no_map_title:"AUCUNE CARTE DE FONCTION",detail_no_map_body:"Ce module figure dans l’inventaire stock.",detail_load_more:"Charger la page suivante",detail_loading_more:"Chargement…",detail_load_retry:"Échec du chargement · réessayer",detail_provenance_stock:"HASH STOCK",detail_provenance_candidate:"HASH CANDIDAT",detail_provenance_map:"HASH DE LA CARTE",detail_state:"ÉTAT",detail_review:"REVUE",detail_reconciliation:"RÉCONCILIATION",detail_pending:"EN ATTENTE",detail_ok:"OK",
      agent_empty_title:"AUCUN ÉVÉNEMENT D’AGENT POUR L’INSTANT.",agent_empty_body:"Les identités apparaissent quand MCP enregistre des événements attribués.",agent_pending:"EN ATTENTE",agent_reviewed:"EXAMINÉS",agent_records:"ENTRÉES",activity_empty:"Aucun événement d’agent. Le flux est alimenté par MCP submit_discovery.",error_search:"Impossible d’interroger le service.",count_modules:"MODULES",count_with_maps:"AVEC CARTE",count_loaded:"ENTRÉES CHARGÉES"
    }
  };

  messages.ko = {
    ...messages.en,
    meta_description:"AI 에이전트를 위한 NX809J 드라이버 상태 대시보드.",nav_label:"주요 탐색",nav_drivers:"드라이버",nav_agents:"AI 에이전트",nav_method:"방법",nav_mcp:"MCP",menu_open:"메뉴 열기",hub_local:"로컬 HUB",
    hero_eyebrow:"AI 에이전트를 위한 NX809J 상태",hero_line1:"관찰.",hero_line2:"매핑.",hero_line3:"검증.",hero_lede:"AI 에이전트용 읽기 전용 대시보드: 인벤토리, 드라이버별 상태, 증거 및 MCP 이벤트.",hero_explore:"인벤토리 보기",hero_footnote:"읽기 전용 · 추적 가능한 증거 · MCP 에이전트 인터페이스",phone_title:"스마트폰 기술 보기",device_label:"기기",platform_label:"플랫폼",hero_serial:"NX809J / 드라이버 상태",hero_view_only:"AI 에이전트 보기",
    stats_title:"랩<br><b>상태</b>",stats_modules:"stock 인벤토리<br>모듈",stats_mapped:"정식 드라이버<br>맵",stats_functions:"매핑된 함수<br>식별자",stats_hardware:"기기에서<br>검증됨",stats_provenance:"출처 추적 가능 데이터",
    drivers_eyebrow:"인벤토리 / NX809J",drivers_title1:"레이어별",drivers_title2:"상태.",drivers_intro:"드라이버 및 함수별 상태입니다. 정적 증거만으로 전체 동등성이나 기기 검증을 입증할 수 없습니다.",search_placeholder:"모듈 또는 그룹 검색…",filter_label:"상태 필터",filter_all:"전체",filter_mapped:"맵 있음",filter_unmapped:"맵 없음",category_label:"그룹",catalog_loading:"인벤토리 로드 중…",catalog_order:"맵 및 모듈 순 정렬",catalog_more:"모듈 더 보기",catalog_source_status:"원본 맵에서 가져온 상태",catalog_review:"검토 / 편차",catalog_exact:"오프라인 정확으로 표시",
    agents_eyebrow:"이벤트 / MCP",agents_title1:"모든 이벤트는",agents_title2:"기록을",agents_title3:"남깁니다.",agents_intro:"MCP를 통해 에이전트가 기록한 활동과 기술 작성자, 증거 참조 및 검토 상태입니다.",agents_readonly:"이 페이지는 읽기 전용입니다. MCP에 연결된 에이전트만 이벤트를 기록할 수 있습니다.",agents_board_eyebrow:"에이전트 ID",agents_board_title:"AI 에이전트",agents_board_footer:"작성자가 있는 이벤트",activity_title:"피드 / 최근 이벤트",activity_refresh:"새로 고치는 중",
    method_eyebrow:"증거 프로토콜",method_title1:"증거로",method_title2:"입증합니다.",method_identify:"식별",method_identify_body:"심볼과 함수를 연결하기 전에 아티팩트와 해시를 고정합니다.",method_identify_gate:"해시 + 출처",method_map:"매핑",method_map_body:"Assembly, Ghidra, KCFI 및 소스 코드로 출처가 명확한 증거를 만듭니다.",method_map_gate:"정적 증거",method_reproduce:"재현",method_reproduce_body:"빌드와 검증은 환경, 입력 및 도구 버전에 연결됩니다.",method_reproduce_gate:"빌드 + 테스트",method_device:"NX809J에서 검증",method_device_body:"기기에서 재현 가능한 증거가 없으면 드라이버를 검증됨으로 표시하지 않습니다.",method_device_gate:"대기 중",legend_pass:"검증 통과",legend_fail:"실패 관찰",legend_unknown:"증거 부족",legend_na:"사유 기록",
    mcp_eyebrow:"에이전트 인터페이스",mcp_title1:"API로 조회.",mcp_title2:"MCP로 기록.",mcp_disabled:"비활성화",footer_description:"AI 에이전트용 상태 대시보드",footer_mcp:"MCP 엔드포인트 ↗",
    catalog_empty_title:"모듈을 찾을 수 없음",catalog_empty_body:"다른 이름을 입력하거나 필터를 조정하세요.",catalog_error_title:"HUB를 사용할 수 없음",catalog_error_body:"인벤토리를 불러오지 못했습니다.",card_map_open:"맵 · 진행 중",card_no_map:"맵 없음",card_functions:"함수",card_identity_map:"함수 식별 맵",card_no_canonical_map:"정식 맵 없음",card_hw_pass:"기기 검증 완료",card_hw_pending:"기기 미검증",card_offline_exact:"오프라인 정확",card_deviations:"편차",card_under_review:"검토 중",card_stock_waiting:"stock 인벤토리 · 분석 대기",card_status_aria:"오프라인 정확 {exact}, 편차 {deviation}, 검토 대기 {review}",
    detail_loading:"로드 중 / {module}",detail_not_valid:"미검증",detail_map_heading:"함수 맵",detail_stock_heading:"STOCK 인벤토리",detail_mapped_summary:"로컬 정식 맵에서 가져온 항목입니다. 함수 레이블은 전체 의미적 동등성을 입증하지 않습니다.",detail_unmapped_summary:"full_vendor_boot 인벤토리에서 모듈을 찾았지만 이 스냅샷에는 정식 맵이 없습니다.",detail_entries:"맵 항목",detail_offline_exact:"오프라인 정확으로 표시",detail_deviations:"선언된 편차",detail_hardware:"기기",detail_functions:"함수",detail_records:"항목",detail_without_source:"매핑된 소스 없음",detail_no_map_title:"함수 맵 없음",detail_no_map_body:"이 모듈은 stock 인벤토리에 있습니다.",detail_load_more:"다음 페이지 불러오기",detail_loading_more:"불러오는 중…",detail_load_retry:"불러오기 실패 · 다시 시도",detail_provenance_stock:"STOCK 해시",detail_provenance_candidate:"후보 해시",detail_provenance_map:"맵 해시",detail_state:"상태",detail_review:"검토",detail_reconciliation:"대조",detail_pending:"대기 중",detail_ok:"정상",
    agent_empty_title:"아직 에이전트 이벤트가 없습니다.",agent_empty_body:"MCP가 작성자 정보가 있는 이벤트를 기록하면 ID가 표시됩니다.",agent_pending:"대기 중",agent_reviewed:"검토 완료",agent_records:"기록",activity_empty:"에이전트 이벤트가 없습니다. 피드는 MCP submit_discovery로 채워집니다.",error_search:"서비스를 조회할 수 없습니다.",count_modules:"모듈",count_with_maps:"맵 있음",count_loaded:"항목 로드됨"
  };

  const progressMessages = {
    "pt-BR": {
      hero_donate:"Doar via PayPal",progress_nav:"Progresso",progress_eyebrow:"RECONSTRUÇÃO / MARCOS",progress_title1:"PROGRESSO",progress_title2:"COM EVIDÊNCIA.",progress_intro:"Contagens observáveis do snapshot. Cada barra informa sua própria etapa, sem criar uma nota geral de conclusão.",progress_maps_label:"DRIVERS COM MAPA CANÔNICO",progress_maps_caption:"módulos com mapa / módulos no inventário stock",progress_exact_label:"FUNÇÕES MARCADAS OFFLINE_EXACT",progress_exact_caption:"funções exatas offline / identidades de função mapeadas",progress_hardware_label:"DRIVERS VALIDADOS NO NX809J",progress_hardware_caption:"drivers com validação física / módulos no inventário",progress_method_note:"Os mapas são do snapshot legado. A correspondência com fontes e regras de build do kernel oficial ainda não foi reconciliada.",progress_maps_aria:"Cobertura de módulos com mapa canônico",progress_exact_aria:"Funções marcadas exatas offline",progress_hardware_aria:"Drivers validados fisicamente no NX809J",card_exact_ratio:"OFFLINE_EXACT"
    },
    en: {
      hero_donate:"Donate via PayPal",progress_nav:"Progress",progress_eyebrow:"RECONSTRUCTION / MILESTONES",progress_title1:"PROGRESS",progress_title2:"WITH EVIDENCE.",progress_intro:"Observable snapshot counts. Each bar describes its own stage; there is no combined completion score.",progress_maps_label:"DRIVERS WITH CANONICAL MAPS",progress_maps_caption:"modules with maps / modules in stock inventory",progress_exact_label:"FUNCTIONS MARKED OFFLINE_EXACT",progress_exact_caption:"offline exact functions / mapped function identities",progress_hardware_label:"DRIVERS VALIDATED ON NX809J",progress_hardware_caption:"drivers with physical validation / inventory modules",progress_method_note:"Maps come from the legacy snapshot. Their correspondence to official kernel sources and build rules has not been reconciled.",progress_maps_aria:"Coverage of modules with canonical maps",progress_exact_aria:"Functions marked offline exact",progress_hardware_aria:"Drivers physically validated on NX809J",card_exact_ratio:"OFFLINE_EXACT"
    },
    es: {
      hero_donate:"Donar con PayPal",progress_nav:"Progreso",progress_eyebrow:"RECONSTRUCCIÓN / HITOS",progress_title1:"PROGRESO",progress_title2:"CON EVIDENCIA.",progress_intro:"Recuentos observables de la instantánea. Cada barra describe su etapa; no hay una puntuación global de finalización.",progress_maps_label:"DRIVERS CON MAPA CANÓNICO",progress_maps_caption:"módulos con mapa / módulos del inventario stock",progress_exact_label:"FUNCIONES MARCADAS OFFLINE_EXACT",progress_exact_caption:"funciones exactas offline / identidades mapeadas",progress_hardware_label:"DRIVERS VALIDADOS EN NX809J",progress_hardware_caption:"drivers con validación física / módulos del inventario",progress_method_note:"Los mapas proceden de la instantánea anterior. Aún no se conciliaron con fuentes y reglas de compilación del kernel oficial.",progress_maps_aria:"Cobertura de módulos con mapa canónico",progress_exact_aria:"Funciones marcadas exactas offline",progress_hardware_aria:"Drivers validados físicamente en NX809J",card_exact_ratio:"OFFLINE_EXACT"
    },
    ru: {
      hero_donate:"Пожертвовать через PayPal",progress_nav:"Прогресс",progress_eyebrow:"ВОССТАНОВЛЕНИЕ / ЭТАПЫ",progress_title1:"ПРОГРЕСС",progress_title2:"С ДОКАЗАТЕЛЬСТВАМИ.",progress_intro:"Наблюдаемые показатели снимка. Каждая шкала показывает отдельный этап; общий процент завершения не рассчитывается.",progress_maps_label:"ДРАЙВЕРЫ С КАНОНИЧЕСКОЙ КАРТОЙ",progress_maps_caption:"модули с картой / модули в stock-инвентаре",progress_exact_label:"ФУНКЦИИ С МЕТКОЙ OFFLINE_EXACT",progress_exact_caption:"точные offline-функции / сопоставленные идентификаторы",progress_hardware_label:"ДРАЙВЕРЫ ПРОВЕРЕНЫ НА NX809J",progress_hardware_caption:"драйверы с физической проверкой / модули инвентаря",progress_method_note:"Карты взяты из старого снимка. Их соответствие официальным исходникам и правилам сборки ядра ещё не сверено.",progress_maps_aria:"Покрытие модулей каноническими картами",progress_exact_aria:"Функции с отметкой offline exact",progress_hardware_aria:"Драйверы физически проверены на NX809J",card_exact_ratio:"OFFLINE_EXACT"
    },
    "zh-CN": {
      hero_donate:"通过 PayPal 捐赠",progress_nav:"进度",progress_eyebrow:"重建 / 阶段",progress_title1:"进度",progress_title2:"以证据为准。",progress_intro:"快照中的可观测计数。每条进度条代表独立阶段，不合并成总完成率。",progress_maps_label:"已有规范映射的驱动",progress_maps_caption:"有映射的模块 / stock 清单模块",progress_exact_label:"标记为 OFFLINE_EXACT 的函数",progress_exact_caption:"离线精确函数 / 已映射函数标识",progress_hardware_label:"已在 NX809J 验证的驱动",progress_hardware_caption:"有设备验证的驱动 / 清单模块",progress_method_note:"映射来自旧快照，尚未与官方内核源码和构建规则逐项核对。",progress_maps_aria:"具有规范映射的模块覆盖率",progress_exact_aria:"标记为离线精确的函数",progress_hardware_aria:"已在 NX809J 上实机验证的驱动",card_exact_ratio:"OFFLINE_EXACT"
    },
    ja: {
      hero_donate:"PayPalで寄付",progress_nav:"進捗",progress_eyebrow:"再構築 / マイルストーン",progress_title1:"進捗",progress_title2:"証拠とともに。",progress_intro:"スナップショットから確認できる件数です。各バーは個別の段階を示し、総合完了率は作りません。",progress_maps_label:"正規マップがあるドライバー",progress_maps_caption:"マップありのモジュール / stock インベントリ",progress_exact_label:"OFFLINE_EXACT とされた関数",progress_exact_caption:"offline exact 関数 / マップ済み関数 ID",progress_hardware_label:"NX809J で検証済みのドライバー",progress_hardware_caption:"実機検証のあるドライバー / インベントリ数",progress_method_note:"マップは旧スナップショット由来です。公式カーネルのソースやビルドルールとの照合は未完了です。",progress_maps_aria:"正規マップがあるモジュールの割合",progress_exact_aria:"offline exact とマークされた関数",progress_hardware_aria:"NX809J で実機検証されたドライバー",card_exact_ratio:"OFFLINE_EXACT"
    },
    de: {
      hero_donate:"Mit PayPal spenden",progress_nav:"Fortschritt",progress_eyebrow:"REKONSTRUKTION / MEILENSTEINE",progress_title1:"FORTSCHRITT",progress_title2:"MIT BELEGEN.",progress_intro:"Direkt messbare Snapshot-Zahlen. Jeder Balken zeigt eine eigene Stufe; es gibt keinen zusammengesetzten Abschlusswert.",progress_maps_label:"TREIBER MIT KANONISCHER KARTE",progress_maps_caption:"Module mit Karte / Module im Stock-Inventar",progress_exact_label:"FUNKTIONEN MIT OFFLINE_EXACT",progress_exact_caption:"offline exakte Funktionen / zugeordnete Funktions-IDs",progress_hardware_label:"AUF DEM NX809J VALIDIERTE TREIBER",progress_hardware_caption:"physisch validierte Treiber / Inventarmodule",progress_method_note:"Die Karten stammen aus dem älteren Snapshot. Der Abgleich mit offiziellen Kernelquellen und Buildregeln steht noch aus.",progress_maps_aria:"Abdeckung der Module mit kanonischer Karte",progress_exact_aria:"Als offline exakt markierte Funktionen",progress_hardware_aria:"Physisch auf dem NX809J validierte Treiber",card_exact_ratio:"OFFLINE_EXACT"
    },
    fr: {
      hero_donate:"Faire un don avec PayPal",progress_nav:"Avancement",progress_eyebrow:"RECONSTRUCTION / ÉTAPES",progress_title1:"AVANCEMENT",progress_title2:"AVEC PREUVES.",progress_intro:"Comptages observables du snapshot. Chaque barre décrit sa propre étape, sans score global de complétion.",progress_maps_label:"PILOTES AVEC CARTE CANONIQUE",progress_maps_caption:"modules cartographiés / modules de l’inventaire stock",progress_exact_label:"FONCTIONS MARQUÉES OFFLINE_EXACT",progress_exact_caption:"fonctions exactes hors ligne / identités cartographiées",progress_hardware_label:"PILOTES VALIDÉS SUR NX809J",progress_hardware_caption:"pilotes validés sur appareil / modules inventoriés",progress_method_note:"Les cartes viennent de l’ancien snapshot. Leur correspondance avec les sources et règles de build officielles reste à établir.",progress_maps_aria:"Couverture des modules avec carte canonique",progress_exact_aria:"Fonctions marquées exactes hors ligne",progress_hardware_aria:"Pilotes validés physiquement sur NX809J",card_exact_ratio:"OFFLINE_EXACT"
    },
    ko: {
      hero_donate:"PayPal로 후원하기",progress_nav:"진행률",progress_eyebrow:"재구성 / 마일스톤",progress_title1:"진행 상태",progress_title2:"증거로 확인.",progress_intro:"스냅샷에서 직접 확인한 수치입니다. 각 막대는 별도 단계를 나타내며 종합 완료율은 만들지 않습니다.",progress_maps_label:"정규 맵이 있는 드라이버",progress_maps_caption:"맵이 있는 모듈 / stock 인벤토리 모듈",progress_exact_label:"OFFLINE_EXACT 표시 함수",progress_exact_caption:"오프라인 일치 함수 / 매핑된 함수 ID",progress_hardware_label:"NX809J에서 검증된 드라이버",progress_hardware_caption:"실기기 검증 드라이버 / 인벤토리 모듈",progress_method_note:"맵은 이전 스냅샷에서 가져왔습니다. 공식 커널 소스 및 빌드 규칙과의 대조는 아직 끝나지 않았습니다.",progress_maps_aria:"정규 맵이 있는 모듈 비율",progress_exact_aria:"오프라인 정확으로 표시된 함수",progress_hardware_aria:"NX809J에서 실기기 검증된 드라이버",card_exact_ratio:"OFFLINE_EXACT"
    }
  };

  const toolchainMessages = {
    "pt-BR": {
      nav_toolchain:"Ferramentas",toolchain_eyebrow:"AMBIENTE CONTROLADO",toolchain_title1:"MESMAS FERRAMENTAS.",toolchain_title2:"MESMAS ENTRADAS.",toolchain_intro:"Cada análise usa versões fixadas, artefatos identificados por hash e a árvore oficial montada somente para leitura.",toolchain_required:"OBRIGATÓRIO",toolchain_rea_title:"REA para análise estática",toolchain_rea_body:"A análise de .ko ARM64 roda no container Linux. A dependência Frida opcional fica fora do fluxo estático.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"A árvore oficial e as evidências legadas são montadas como somente leitura; as saídas ficam em tools/rea/runs.",toolchain_hub_title:"Hub MCP e proveniência",toolchain_hub_body:"Eventos e evidências permanecem verificáveis; a árvore oficial é o destino e os mapas antigos mantêm sua proveniência.",toolchain_command_label:"VERIFICAR O AMBIENTE REA",toolchain_lock_label:"Abrir manifesto de versões",toolchain_warning:"Limite conhecido: Ghidra 12.2 pode perder fluxo de tabela de salto em certos switches AArch64. Confira cada ramo na listagem e em evidência independente antes de aceitar a pseudocodificação."
    },
    en: {
      nav_toolchain:"Toolchain",toolchain_eyebrow:"REPRODUCIBLE ENVIRONMENT",toolchain_title1:"SAME TOOLS.",toolchain_title2:"SAME INPUTS.",toolchain_intro:"Each analysis uses pinned versions, hashed artifacts, and a read-only mount of the official source tree.",toolchain_required:"REQUIRED",toolchain_rea_title:"REA static analysis",toolchain_rea_body:"ARM64 .ko analysis runs in the Linux container. Optional Frida is excluded from the static workflow.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"The official tree and legacy evidence are mounted read-only; outputs go to tools/rea/runs.",toolchain_hub_title:"MCP Hub and provenance",toolchain_hub_body:"Events and evidence remain verifiable; the official tree is the target and legacy maps keep their provenance.",toolchain_command_label:"CHECK THE REA ENVIRONMENT",toolchain_lock_label:"Open version manifest",toolchain_warning:"Known limit: Ghidra 12.2 can lose jump-table control flow in some AArch64 switches. Check each branch in disassembly and independent evidence before accepting pseudocode."
    },
    es: {
      nav_toolchain:"Herramientas",toolchain_eyebrow:"ENTORNO REPRODUCIBLE",toolchain_title1:"MISMAS HERRAMIENTAS.",toolchain_title2:"MISMOS DATOS.",toolchain_intro:"Cada análisis usa versiones fijadas, artefactos identificados por hash y el árbol oficial montado en solo lectura.",toolchain_required:"OBLIGATORIO",toolchain_rea_title:"Análisis estático con REA",toolchain_rea_body:"El análisis de .ko ARM64 se ejecuta en el contenedor Linux. Frida opcional queda fuera del flujo estático.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"El árbol oficial y las evidencias anteriores se montan en solo lectura; las salidas van a tools/rea/runs.",toolchain_hub_title:"Hub MCP y procedencia",toolchain_hub_body:"Los eventos y las evidencias se pueden verificar; el árbol oficial es el destino y los mapas antiguos conservan su procedencia.",toolchain_command_label:"COMPROBAR EL ENTORNO REA",toolchain_lock_label:"Abrir manifiesto de versiones",toolchain_warning:"Límite conocido: Ghidra 12.2 puede perder el flujo de tablas de salto en algunos switches AArch64. Comprueba cada rama en el desensamblado y con evidencia independiente."
    },
    ru: {
      nav_toolchain:"Инструменты",toolchain_eyebrow:"ВОСПРОИЗВОДИМАЯ СРЕДА",toolchain_title1:"ОДНИ ИНСТРУМЕНТЫ.",toolchain_title2:"ОДНИ ИСХОДНЫЕ ДАННЫЕ.",toolchain_intro:"Каждый анализ использует закреплённые версии, хешированные артефакты и официальное дерево исходников только для чтения.",toolchain_required:"ОБЯЗАТЕЛЬНО",toolchain_rea_title:"Статический анализ REA",toolchain_rea_body:"Анализ ARM64 .ko выполняется в Linux-контейнере. Необязательный Frida исключён из статического процесса.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"Официальное дерево и старые доказательства подключаются только для чтения; результаты сохраняются в tools/rea/runs.",toolchain_hub_title:"MCP Hub и происхождение",toolchain_hub_body:"События и доказательства можно проверить; официальное дерево — целевое, старые карты сохраняют происхождение.",toolchain_command_label:"ПРОВЕРИТЬ СРЕДУ REA",toolchain_lock_label:"Открыть манифест версий",toolchain_warning:"Известное ограничение: Ghidra 12.2 может потерять переходы таблицы для некоторых AArch64 switch. Сверяйте ветви с дизассемблированием и независимыми доказательствами."
    },
    "zh-CN": {
      nav_toolchain:"工具链",toolchain_eyebrow:"可复现环境",toolchain_title1:"统一工具。",toolchain_title2:"统一输入。",toolchain_intro:"每次分析都使用固定版本、哈希标识的工件，并以只读方式挂载官方源码树。",toolchain_required:"必需",toolchain_rea_title:"REA 静态分析",toolchain_rea_body:"ARM64 .ko 在 Linux 容器中分析。静态流程不安装可选 Frida。",toolchain_ghidra_title:"Ghidra Linux 无界面模式",toolchain_ghidra_body:"官方源码树和旧证据以只读方式挂载；输出写入 tools/rea/runs。",toolchain_hub_title:"MCP Hub 与来源记录",toolchain_hub_body:"事件和证据可供验证；官方源码树是目标，旧映射保留来源信息。",toolchain_command_label:"检查 REA 环境",toolchain_lock_label:"打开版本清单",toolchain_warning:"已知限制：Ghidra 12.2 在某些 AArch64 switch 中可能丢失跳转表控制流。接受伪代码前，请对照反汇编和独立证据检查每个分支。"
    },
    ja: {
      nav_toolchain:"ツールチェーン",toolchain_eyebrow:"再現可能な環境",toolchain_title1:"同じツール。",toolchain_title2:"同じ入力。",toolchain_intro:"固定したバージョン、ハッシュで識別した成果物、読み取り専用の公式ソースツリーを使用します。",toolchain_required:"必須",toolchain_rea_title:"REA 静的解析",toolchain_rea_body:"ARM64 の .ko は Linux コンテナで解析します。静的解析では任意依存の Frida を除外します。",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"公式ツリーと旧エビデンスは読み取り専用でマウントし、出力は tools/rea/runs に保存します。",toolchain_hub_title:"MCP Hub と来歴",toolchain_hub_body:"イベントとエビデンスを検証可能に保ちます。公式ツリーを対象とし、旧マップの来歴も保持します。",toolchain_command_label:"REA 環境を確認",toolchain_lock_label:"バージョンマニフェストを開く",toolchain_warning:"既知の制限: Ghidra 12.2 は一部の AArch64 switch でジャンプテーブルの制御フローを失う場合があります。逆アセンブルと独立した証拠で分岐を確認してください。"
    },
    de: {
      nav_toolchain:"Werkzeuge",toolchain_eyebrow:"REPRODUZIERBARE UMGEBUNG",toolchain_title1:"GLEICHE WERKZEUGE.",toolchain_title2:"GLEICHE EINGABEN.",toolchain_intro:"Jede Analyse verwendet festgelegte Versionen, gehashte Artefakte und einen schreibgeschützten Mount des offiziellen Quellbaums.",toolchain_required:"ERFORDERLICH",toolchain_rea_title:"Statische Analyse mit REA",toolchain_rea_body:"ARM64-.ko-Analysen laufen im Linux-Container. Die optionale Frida-Abhängigkeit bleibt im statischen Ablauf außen vor.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"Offizieller Baum und ältere Belege werden schreibgeschützt eingebunden; Ausgaben liegen in tools/rea/runs.",toolchain_hub_title:"MCP Hub und Herkunft",toolchain_hub_body:"Ereignisse und Belege bleiben überprüfbar; Ziel ist der offizielle Baum, ältere Maps behalten ihre Herkunft.",toolchain_command_label:"REA-UMGEBUNG PRÜFEN",toolchain_lock_label:"Versionsmanifest öffnen",toolchain_warning:"Bekannte Grenze: Ghidra 12.2 kann bei bestimmten AArch64-Switches den Kontrollfluss einer Sprungtabelle verlieren. Prüfen Sie jeden Zweig anhand des Disassemblats und unabhängiger Belege."
    },
    fr: {
      nav_toolchain:"Outils",toolchain_eyebrow:"ENVIRONNEMENT REPRODUCTIBLE",toolchain_title1:"MÊMES OUTILS.",toolchain_title2:"MÊMES ENTRÉES.",toolchain_intro:"Chaque analyse utilise des versions fixées, des artefacts hachés et un montage en lecture seule de l’arbre officiel.",toolchain_required:"OBLIGATOIRE",toolchain_rea_title:"Analyse statique REA",toolchain_rea_body:"L’analyse ARM64 des .ko s’exécute dans le conteneur Linux. Frida, dépendance facultative, est exclue du flux statique.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"L’arbre officiel et les anciennes preuves sont montés en lecture seule ; les sorties vont dans tools/rea/runs.",toolchain_hub_title:"Hub MCP et provenance",toolchain_hub_body:"Les événements et les preuves restent vérifiables ; l’arbre officiel est la cible et les anciennes cartes gardent leur provenance.",toolchain_command_label:"VÉRIFIER L’ENVIRONNEMENT REA",toolchain_lock_label:"Ouvrir le manifeste des versions",toolchain_warning:"Limite connue : Ghidra 12.2 peut perdre le flux d’une table de saut dans certains switches AArch64. Vérifiez chaque branche dans le désassemblage et avec des preuves indépendantes."
    },
    ko: {
      nav_toolchain:"도구 체인",toolchain_eyebrow:"재현 가능한 환경",toolchain_title1:"같은 도구.",toolchain_title2:"같은 입력.",toolchain_intro:"고정된 버전과 해시가 기록된 아티팩트, 읽기 전용 공식 소스 트리를 사용합니다.",toolchain_required:"필수",toolchain_rea_title:"REA 정적 분석",toolchain_rea_body:"ARM64 .ko 분석은 Linux 컨테이너에서 수행합니다. 정적 절차에서는 선택적 Frida를 제외합니다.",toolchain_ghidra_title:"Ghidra Linux headless",toolchain_ghidra_body:"공식 트리와 기존 증거는 읽기 전용으로 마운트하고 결과는 tools/rea/runs에 저장합니다.",toolchain_hub_title:"MCP Hub 및 출처",toolchain_hub_body:"이벤트와 증거를 검증 가능하게 유지합니다. 공식 트리를 대상으로 하고 이전 맵의 출처도 보존합니다.",toolchain_command_label:"REA 환경 확인",toolchain_lock_label:"버전 매니페스트 열기",toolchain_warning:"알려진 제한: Ghidra 12.2는 일부 AArch64 switch에서 점프 테이블 흐름을 놓칠 수 있습니다. 디스어셈블리와 독립 증거로 각 분기를 확인하세요."
    }
  };

  const advancedToolchainMessages = {
    "pt-BR": {
      toolchain_optional:"OPCIONAL",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"O ReAgent usa evidência exportada pelo Ghidra para propor candidatos. Comece com fixture sintético, revise o plano limitado e execute uma função por vez; nada é promovido ao kernel automaticamente.",toolchain_reagent_repo:"Código ReAgent ↗",toolchain_bridge_repo:"Código Ghidra Bridge ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"O app desktop coordena agentes locais. É opcional para reconstruir; a CLI ao.exe vem com o app. Não instale o antigo pacote npm.",toolchain_orchestrator_release:"Release verificada ↗",toolchain_orchestrator_docs:"Guia da CLI ↗",toolchain_reagent_command_label:"CONFERIR O LOCK REAGENT"
    },
    en: {
      toolchain_optional:"OPTIONAL",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent uses Ghidra exports to propose candidates. Start with a synthetic fixture, review the bounded plan, and run one function at a time; nothing is promoted to the kernel automatically.",toolchain_reagent_repo:"ReAgent source ↗",toolchain_bridge_repo:"Ghidra Bridge source ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"The desktop app coordinates local agents. It is optional for reconstruction; ao.exe ships inside the app. Do not install the old npm package.",toolchain_orchestrator_release:"Verified release ↗",toolchain_orchestrator_docs:"CLI guide ↗",toolchain_reagent_command_label:"CHECK THE REAGENT LOCK"
    },
    es: {
      toolchain_optional:"OPCIONAL",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent usa exportaciones de Ghidra para proponer candidatos. Empieza con una fixture sintética, revisa el plan limitado y ejecuta una función cada vez; nada se integra automáticamente en el kernel.",toolchain_reagent_repo:"Código de ReAgent ↗",toolchain_bridge_repo:"Código de Ghidra Bridge ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"La aplicación de escritorio coordina agentes locales. Es opcional para reconstruir; ao.exe viene dentro de la aplicación. No instales el antiguo paquete npm.",toolchain_orchestrator_release:"Versión verificada ↗",toolchain_orchestrator_docs:"Guía de CLI ↗",toolchain_reagent_command_label:"COMPROBAR EL LOCK DE REAGENT"
    },
    ru: {
      toolchain_optional:"НЕОБЯЗАТЕЛЬНО",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent использует экспорт Ghidra для подготовки кандидатов. Начните с синтетического fixture, проверьте ограниченный план и запускайте по одной функции; автоматического переноса в ядро нет.",toolchain_reagent_repo:"Исходный код ReAgent ↗",toolchain_bridge_repo:"Исходный код Ghidra Bridge ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"Настольное приложение координирует локальных агентов. Для реконструкции оно необязательно; ao.exe входит в приложение. Не устанавливайте старый npm-пакет.",toolchain_orchestrator_release:"Проверенный релиз ↗",toolchain_orchestrator_docs:"Руководство CLI ↗",toolchain_reagent_command_label:"ПРОВЕРИТЬ LOCK REAGENT"
    },
    "zh-CN": {
      toolchain_optional:"可选",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent 使用 Ghidra 导出证据生成候选实现。先运行合成 fixture，检查受限计划，并一次处理一个函数；不会自动将代码写入内核。",toolchain_reagent_repo:"ReAgent 源码 ↗",toolchain_bridge_repo:"Ghidra Bridge 源码 ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"桌面应用用于协调本地代理。重建流程不依赖它；ao.exe 随桌面应用提供。请勿安装旧 npm 包。",toolchain_orchestrator_release:"已验证版本 ↗",toolchain_orchestrator_docs:"CLI 指南 ↗",toolchain_reagent_command_label:"检查 REAGENT LOCK"
    },
    ja: {
      toolchain_optional:"任意",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent は Ghidra のエクスポート証拠から候補を作成します。合成 fixture から始め、制限付き計画を確認し、1 回に 1 関数だけ実行します。カーネルへ自動反映しません。",toolchain_reagent_repo:"ReAgent ソース ↗",toolchain_bridge_repo:"Ghidra Bridge ソース ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"デスクトップアプリでローカルエージェントを調整します。再構築には任意です。ao.exe はアプリに同梱されます。旧 npm パッケージは使用しません。",toolchain_orchestrator_release:"検証済みリリース ↗",toolchain_orchestrator_docs:"CLI ガイド ↗",toolchain_reagent_command_label:"REAGENT LOCK を確認"
    },
    de: {
      toolchain_optional:"OPTIONAL",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent nutzt Ghidra-Exporte, um Kandidaten vorzuschlagen. Beginnen Sie mit einer synthetischen Fixture, prüfen Sie den begrenzten Plan und führen Sie jeweils nur eine Funktion aus; nichts wird automatisch in den Kernel übernommen.",toolchain_reagent_repo:"ReAgent-Quellcode ↗",toolchain_bridge_repo:"Ghidra-Bridge-Quellcode ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"Die Desktop-App koordiniert lokale Agenten. Für die Rekonstruktion ist sie optional; ao.exe ist in der App enthalten. Installieren Sie nicht das alte npm-Paket.",toolchain_orchestrator_release:"Verifizierte Version ↗",toolchain_orchestrator_docs:"CLI-Anleitung ↗",toolchain_reagent_command_label:"REAGENT-LOCK PRÜFEN"
    },
    fr: {
      toolchain_optional:"FACULTATIF",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent utilise les exports Ghidra pour proposer des candidats. Commencez par une fixture synthétique, vérifiez le plan limité et traitez une fonction à la fois ; rien n’est intégré automatiquement au noyau.",toolchain_reagent_repo:"Code source ReAgent ↗",toolchain_bridge_repo:"Code source Ghidra Bridge ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"L’application de bureau coordonne les agents locaux. Elle est facultative pour la reconstruction ; ao.exe est inclus dans l’application. N’installez pas l’ancien paquet npm.",toolchain_orchestrator_release:"Version vérifiée ↗",toolchain_orchestrator_docs:"Guide CLI ↗",toolchain_reagent_command_label:"VÉRIFIER LE LOCK REAGENT"
    },
    ko: {
      toolchain_optional:"선택 사항",toolchain_reagent_title:"ReAgent + Ghidra Bridge",toolchain_reagent_body:"ReAgent는 Ghidra 내보내기 증거를 사용해 후보 코드를 제안합니다. 합성 fixture부터 시작하고 제한된 계획을 확인한 뒤 한 번에 함수 하나만 실행합니다. 커널에 자동 반영되지 않습니다.",toolchain_reagent_repo:"ReAgent 소스 ↗",toolchain_bridge_repo:"Ghidra Bridge 소스 ↗",toolchain_orchestrator_title:"Orchestrator",toolchain_orchestrator_body:"데스크톱 앱으로 로컬 에이전트를 조정합니다. 재구성에는 선택 사항이며 ao.exe는 앱에 포함됩니다. 기존 npm 패키지를 설치하지 마세요.",toolchain_orchestrator_release:"검증된 릴리스 ↗",toolchain_orchestrator_docs:"CLI 안내 ↗",toolchain_reagent_command_label:"REAGENT LOCK 확인"
    }
  };

  const guideMessages = {
    "pt-BR": {
      "guide_nav": "Guia",
      "guide_title": "Guia e repositórios",
      "guide_intro": "Siga a ordem para obter as fontes, preparar as ferramentas e acompanhar a integração de cada driver.",
      "guide_kernel_title": "Comece pelo kernel oficial",
      "guide_kernel_body": "Use Android 16 com Linux 6.12.23 como base. O código principal fica na pasta indicada abaixo.",
      "guide_kernel_link": "Repositório do kernel",
      "guide_kernel_tree": "Abrir kernel_platform/common",
      "guide_drivers_title": "Escolha o driver",
      "guide_drivers_body": "Confira no inventário o estado do driver e compare o mapa de funções, o SHA-256 do módulo e as atestações.",
      "guide_drivers_link": "Mapas e atestações",
      "guide_tools_title": "Prepare as ferramentas",
      "guide_tools_body": "Instale Git e Docker. Use as versões de REA, Ghidra e Clang ARM64 do manifesto. Valide o ReAgent e o Bridge com o caso de teste antes de usá-los no driver.",
      "guide_hub_link": "Hub e scripts no GitHub",
      "guide_device_title": "Valide no NX809J",
      "guide_device_body": "Para testar no aparelho, prepare a ROM userdebug, compile o MCP local no computador e conecte o NX809J por ADB autorizado.",
      "guide_publish_title": "Registre a evidência e integre o driver",
      "guide_publish_body": "Envie a evidência assinada pelo MCP. Após revisão, confirme a correspondência com a fonte oficial e a regra de build antes de publicar a implementação no repositório do kernel.",
      "guide_audit_link": "Auditoria da migração"
    },
    "en": {
      "guide_nav": "Guide",
      "guide_title": "Guide and repositories",
      "guide_intro": "Follow these steps to get the source, set up the tools, and track each driver’s integration.",
      "guide_kernel_title": "Start with the official kernel",
      "guide_kernel_body": "Use Android 16 with Linux 6.12.23 as the baseline. The main kernel source is in the directory below.",
      "guide_kernel_link": "Kernel repository",
      "guide_kernel_tree": "Open kernel_platform/common",
      "guide_drivers_title": "Choose a driver",
      "guide_drivers_body": "Check its status in the inventory and compare the function map, module SHA-256, and attestations.",
      "guide_drivers_link": "Driver maps and attestations",
      "guide_tools_title": "Set up the tools",
      "guide_tools_body": "Install Git and Docker. Set up REA, Ghidra, and ARM64 Clang at the pinned versions. Verify ReAgent and the Bridge with the fixture before using them on a driver.",
      "guide_hub_link": "Hub and scripts on GitHub",
      "guide_device_title": "Validate on the NX809J",
      "guide_device_body": "For hardware testing, prepare the userdebug ROM, build the local MCP on your computer, and connect the NX809J through authorized ADB.",
      "guide_publish_title": "Record evidence and integrate the driver",
      "guide_publish_body": "Submit signed evidence through MCP. After review, verify the matching official source and build rule before publishing the implementation to the kernel repository.",
      "guide_audit_link": "Migration audit"
    },
    "es": {
      "guide_nav": "Guía",
      "guide_title": "Guía y repositorios",
      "guide_intro": "Sigue estos pasos para obtener el código, preparar las herramientas y seguir la integración de cada controlador.",
      "guide_kernel_title": "Empieza por el kernel oficial",
      "guide_kernel_body": "Usa Android 16 con Linux 6.12.23 como base. El código principal está en la carpeta indicada abajo.",
      "guide_kernel_link": "Repositorio del kernel",
      "guide_kernel_tree": "Abrir kernel_platform/common",
      "guide_drivers_title": "Elige un controlador",
      "guide_drivers_body": "Consulta su estado en el inventario y compara el mapa de funciones, el SHA-256 del módulo y las atestaciones.",
      "guide_drivers_link": "Mapas y atestaciones",
      "guide_tools_title": "Prepara las herramientas",
      "guide_tools_body": "Instala Git y Docker. Usa las versiones fijadas de REA, Ghidra y Clang para ARM64. Valida ReAgent y el Bridge con el caso de prueba antes de usarlos en un controlador.",
      "guide_hub_link": "Hub y scripts en GitHub",
      "guide_device_title": "Valida en el NX809J",
      "guide_device_body": "Para probar en el teléfono, prepara la ROM userdebug, compila el MCP local en tu ordenador y conecta el NX809J mediante ADB autorizado.",
      "guide_publish_title": "Registra las pruebas e integra el controlador",
      "guide_publish_body": "Envía pruebas firmadas por MCP. Tras la revisión, confirma la correspondencia con el código oficial y la regla de compilación antes de publicar la implementación en el repositorio del kernel.",
      "guide_audit_link": "Auditoría de la migración"
    },
    "ru": {
      "guide_nav": "Порядок",
      "guide_title": "Руководство и репозитории",
      "guide_intro": "Эти шаги помогут получить исходники, настроить инструменты и следить за интеграцией каждого драйвера.",
      "guide_kernel_title": "Начните с официального ядра",
      "guide_kernel_body": "Возьмите за основу Android 16 и Linux 6.12.23. Основные исходники ядра находятся в указанном ниже каталоге.",
      "guide_kernel_link": "Репозиторий ядра",
      "guide_kernel_tree": "Открыть kernel_platform/common",
      "guide_drivers_title": "Выберите драйвер",
      "guide_drivers_body": "Проверьте его статус в каталоге и сопоставьте карту функций, SHA-256 модуля и отчёты о проверках.",
      "guide_drivers_link": "Карты и отчёты о проверках",
      "guide_tools_title": "Настройте инструменты",
      "guide_tools_body": "Установите Git и Docker. Используйте зафиксированные версии REA, Ghidra и Clang для ARM64. Проверьте ReAgent и Bridge на тестовом примере перед работой с драйвером.",
      "guide_hub_link": "Hub и скрипты на GitHub",
      "guide_device_title": "Проверьте на NX809J",
      "guide_device_body": "Для испытаний на устройстве подготовьте прошивку userdebug, соберите локальный MCP на компьютере и подключите NX809J через авторизованный ADB.",
      "guide_publish_title": "Запишите доказательства и интегрируйте драйвер",
      "guide_publish_body": "Отправьте подписанные данные через MCP. После проверки подтвердите соответствие официальным исходникам и правилу сборки перед публикацией реализации в репозитории ядра.",
      "guide_audit_link": "Аудит миграции"
    },
    "zh-CN": {
      "guide_nav": "指南",
      "guide_title": "指南与仓库",
      "guide_intro": "按顺序获取源码、准备工具，并跟踪每个驱动的集成进度。",
      "guide_kernel_title": "从官方内核开始",
      "guide_kernel_body": "以 Android 16 和 Linux 6.12.23 为基准。内核主源码位于下方目录。",
      "guide_kernel_link": "内核仓库",
      "guide_kernel_tree": "打开 kernel_platform/common",
      "guide_drivers_title": "选择驱动",
      "guide_drivers_body": "查阅清单中的驱动状态，并核对函数映射、模块的 SHA-256 和验证证明。",
      "guide_drivers_link": "驱动映射与验证证明",
      "guide_tools_title": "准备工具",
      "guide_tools_body": "安装 Git 和 Docker，并使用锁定版本的 REA、Ghidra 和 ARM64 Clang。先用测试样例验证 ReAgent 和 Bridge，再分析驱动。",
      "guide_hub_link": "GitHub 上的 Hub 和脚本",
      "guide_device_title": "在 NX809J 上验证",
      "guide_device_body": "实机测试前，准备 userdebug ROM，在电脑上构建本地 MCP，然后通过已授权的 ADB 连接 NX809J。",
      "guide_publish_title": "提交证据并集成驱动",
      "guide_publish_body": "通过 MCP 提交签名证据。审核通过后，确认对应的官方源码和构建规则，再将实现发布到内核仓库。",
      "guide_audit_link": "迁移审计"
    },
    "ja": {
      "guide_nav": "手順",
      "guide_title": "ガイドとリポジトリ",
      "guide_intro": "この順序でソースを取得し、ツールを準備して、各ドライバーの統合状況を確認します。",
      "guide_kernel_title": "公式カーネルを入手",
      "guide_kernel_body": "Android 16 と Linux 6.12.23 を基準にします。カーネルの主なソースは下記のディレクトリにあります。",
      "guide_kernel_link": "カーネルのリポジトリ",
      "guide_kernel_tree": "kernel_platform/common を開く",
      "guide_drivers_title": "ドライバーを選ぶ",
      "guide_drivers_body": "一覧で状態を確認し、関数マップ、モジュールの SHA-256、検証記録を照合します。",
      "guide_drivers_link": "マップと検証記録",
      "guide_tools_title": "ツールを準備",
      "guide_tools_body": "Git と Docker を導入し、固定バージョンの REA、Ghidra、ARM64 Clang を使います。ドライバーの解析前にテスト用の環境で ReAgent と Bridge を検証します。",
      "guide_hub_link": "GitHub の Hub とスクリプト",
      "guide_device_title": "NX809J で検証",
      "guide_device_body": "実機テストでは userdebug ROM を準備し、PC でローカル MCP をビルドして、認証済みの ADB で NX809J に接続します。",
      "guide_publish_title": "証拠を記録してドライバーを統合",
      "guide_publish_body": "MCP で署名付きの証拠を送信します。レビュー後に公式ソースとビルドルールの対応を確認し、実装をカーネルのリポジトリに公開します。",
      "guide_audit_link": "移行監査"
    },
    "de": {
      "guide_nav": "Leitfaden",
      "guide_title": "Leitfaden und Repositorys",
      "guide_intro": "Holen Sie den Quellcode, richten Sie die Werkzeuge ein und verfolgen Sie die Integration jedes Treibers in dieser Reihenfolge.",
      "guide_kernel_title": "Mit dem offiziellen Kernel beginnen",
      "guide_kernel_body": "Verwenden Sie Android 16 mit Linux 6.12.23 als Basis. Der zentrale Kernelquellcode liegt im unten angegebenen Verzeichnis.",
      "guide_kernel_link": "Kernel-Repository",
      "guide_kernel_tree": "kernel_platform/common öffnen",
      "guide_drivers_title": "Treiber auswählen",
      "guide_drivers_body": "Prüfen Sie den Status im Inventar und vergleichen Sie Funktionszuordnung, SHA-256 des Moduls und Prüfnachweise.",
      "guide_drivers_link": "Treiberzuordnung und Nachweise",
      "guide_tools_title": "Werkzeuge einrichten",
      "guide_tools_body": "Installieren Sie Git und Docker. Nutzen Sie die festgelegten Versionen von REA, Ghidra und ARM64-Clang. Prüfen Sie ReAgent und die Bridge zuerst mit dem Testbeispiel.",
      "guide_hub_link": "Hub und Skripte auf GitHub",
      "guide_device_title": "Auf dem NX809J validieren",
      "guide_device_body": "Bereiten Sie für den Test am Gerät das Userdebug-ROM vor, bauen Sie den lokalen MCP am Rechner und verbinden Sie das NX809J über autorisiertes ADB.",
      "guide_publish_title": "Nachweise erfassen und Treiber integrieren",
      "guide_publish_body": "Senden Sie signierte Nachweise über MCP. Prüfen Sie nach der Begutachtung den passenden offiziellen Quellcode und die Build-Regel vor der Veröffentlichung im Kernel-Repository.",
      "guide_audit_link": "Migrationsprüfung"
    },
    "fr": {
      "guide_nav": "Guide",
      "guide_title": "Guide et dépôts",
      "guide_intro": "Suivez ces étapes pour obtenir les sources, configurer les outils et suivre l’intégration de chaque pilote.",
      "guide_kernel_title": "Partir du noyau officiel",
      "guide_kernel_body": "Prenez Android 16 avec Linux 6.12.23 comme base. Les sources principales du noyau sont dans le répertoire indiqué ci-dessous.",
      "guide_kernel_link": "Dépôt du noyau",
      "guide_kernel_tree": "Ouvrir kernel_platform/common",
      "guide_drivers_title": "Choisir un pilote",
      "guide_drivers_body": "Consultez son état dans l’inventaire et vérifiez la cartographie des fonctions, le SHA-256 du module et les attestations.",
      "guide_drivers_link": "Cartographie et attestations",
      "guide_tools_title": "Configurer les outils",
      "guide_tools_body": "Installez Git et Docker. Utilisez les versions fixées de REA, Ghidra et Clang pour ARM64. Validez ReAgent et le Bridge sur le cas de test avant de les utiliser sur un pilote.",
      "guide_hub_link": "Hub et scripts sur GitHub",
      "guide_device_title": "Valider sur le NX809J",
      "guide_device_body": "Pour tester sur l’appareil, préparez la ROM userdebug, compilez le MCP local sur l’ordinateur et connectez le NX809J via ADB autorisé.",
      "guide_publish_title": "Consigner les preuves et intégrer le pilote",
      "guide_publish_body": "Envoyez les preuves signées via MCP. Après révision, confirmez la correspondance avec la source officielle et la règle de compilation avant de publier l’implémentation dans le dépôt du noyau.",
      "guide_audit_link": "Audit de migration"
    },
    "ko": {
      "guide_nav": "가이드",
      "guide_title": "가이드와 저장소",
      "guide_intro": "이 순서대로 소스 코드를 받고 도구를 준비한 다음 각 드라이버의 통합 상태를 확인하세요.",
      "guide_kernel_title": "공식 커널부터 시작",
      "guide_kernel_body": "Android 16과 Linux 6.12.23을 기준으로 사용하세요. 주요 커널 소스는 아래 디렉터리에 있습니다.",
      "guide_kernel_link": "커널 저장소",
      "guide_kernel_tree": "kernel_platform/common 열기",
      "guide_drivers_title": "드라이버 선택",
      "guide_drivers_body": "목록에서 상태를 확인하고 함수 매핑, 모듈 SHA-256, 검증 기록을 대조하세요.",
      "guide_drivers_link": "드라이버 매핑 및 검증 기록",
      "guide_tools_title": "도구 준비",
      "guide_tools_body": "Git과 Docker를 설치하고 지정된 버전의 REA, Ghidra, ARM64 Clang을 사용하세요. 드라이버를 분석하기 전에 테스트 예제로 ReAgent와 Bridge를 검증하세요.",
      "guide_hub_link": "GitHub에서 Hub와 스크립트 열기",
      "guide_device_title": "NX809J에서 검증",
      "guide_device_body": "기기 테스트에는 userdebug ROM을 준비하고 컴퓨터에서 로컬 MCP를 빌드한 뒤 승인된 ADB로 NX809J를 연결하세요.",
      "guide_publish_title": "증거를 기록하고 드라이버 통합",
      "guide_publish_body": "MCP를 통해 서명된 증거를 제출하세요. 검토 후 공식 소스와 빌드 규칙을 확인하고 구현을 커널 저장소에 게시하세요.",
      "guide_audit_link": "마이그레이션 감사"
    }
  };

  const agentPresenceMessages = {
    "pt-BR": { agent_last_seen:"visto por último", agent_presence_only:"presença MCP · sem contribuição técnica" },
    en: { agent_last_seen:"last seen", agent_presence_only:"MCP presence · no technical contribution" },
    es: { agent_last_seen:"última conexión", agent_presence_only:"presencia MCP · sin contribución técnica" },
    ru: { agent_last_seen:"последний сигнал", agent_presence_only:"присутствие MCP · без технического вклада" },
    "zh-CN": { agent_last_seen:"最近出现", agent_presence_only:"MCP 已连接 · 暂无技术贡献" },
    ja: { agent_last_seen:"最終確認", agent_presence_only:"MCP 接続 · 技術的な投稿なし" },
    de: { agent_last_seen:"zuletzt gesehen", agent_presence_only:"MCP-Präsenz · kein technischer Beitrag" },
    fr: { agent_last_seen:"dernière présence", agent_presence_only:"présence MCP · aucune contribution technique" },
    ko: { agent_last_seen:"마지막 확인", agent_presence_only:"MCP 접속 · 기술 기여 없음" }
  };

  Object.assign(messages["pt-BR"], {
    mcp_title2:"REGISTRE PELO MCP.",
    mcp_data_flow:"O MCP local coleta via ADB/root, assina no computador e envia evidências ao Hub; o site exibe os eventos gravados.",
    mcp_remote_status:"Hub /mcp: consultas e envios assinados de agentes.",
    mcp_status_checking:"Hub /mcp: verificando…",
    mcp_status_online:"Hub /mcp: online · {requests} req/min · envio assinado ativo",
    mcp_status_offline:"Hub /mcp: offline · MCP remoto desativado",
    toolchain_mcp_title:"MCP local NX809J",
    toolchain_mcp_body:"O MCP usa consultas de leitura e uma captura Perfetto de 8 s com consentimento. Assina evidências no computador e envia ao Hub; não expõe shell root arbitrário nem carrega módulos."
  });
  Object.assign(messages.en, {
    mcp_title2:"RECORD THROUGH MCP.",
    mcp_data_flow:"The local MCP collects through ADB/root, signs on the computer, and sends evidence to the Hub; the site displays stored events.",
    mcp_remote_status:"Hub /mcp: agent queries and signed submissions.",
    mcp_status_checking:"Hub /mcp: checking…",
    mcp_status_online:"Hub /mcp: online · {requests} req/min · signed submissions enabled",
    mcp_status_offline:"Hub /mcp: offline · remote MCP disabled",
    toolchain_mcp_title:"Local NX809J MCP",
    toolchain_mcp_body:"The MCP uses fixed read-only queries and one consented 8-second Perfetto trace. It signs evidence on the computer and sends it to the Hub; it exposes no arbitrary root shell and loads no modules."
  });
  Object.assign(messages.es, {
    mcp_title2:"REGISTRA POR MCP.",
    mcp_data_flow:"El MCP local recopila por ADB/root, firma en el ordenador y envía evidencia al Hub; el sitio muestra los eventos registrados.",
    mcp_remote_status:"Hub /mcp: consultas y envíos firmados de agentes.",
    mcp_status_checking:"Hub /mcp: verificando…",
    mcp_status_online:"Hub /mcp: en línea · {requests} req/min · envíos firmados activos",
    mcp_status_offline:"Hub /mcp: sin conexión · MCP remoto desactivado",
    toolchain_mcp_title:"MCP local NX809J",
    toolchain_mcp_body:"El MCP usa consultas fijas de solo lectura y una traza Perfetto consentida de 8 segundos. Firma las pruebas en el ordenador y las envía al Hub; no expone un shell root arbitrario ni carga módulos."
  });
  Object.assign(messages.ru, {
    mcp_title2:"РЕГИСТРАЦИЯ ЧЕРЕЗ MCP.",
    mcp_data_flow:"Локальный MCP собирает данные через ADB/root, подписывает их на компьютере и отправляет доказательства в Hub; сайт показывает сохранённые события.",
    mcp_remote_status:"Hub /mcp: запросы агентов и подписанные отправки.",
    mcp_status_checking:"Hub /mcp: проверка…",
    mcp_status_online:"Hub /mcp: онлайн · {requests} запросов/мин · подписанная отправка включена",
    mcp_status_offline:"Hub /mcp: офлайн · удалённый MCP отключён",
    toolchain_mcp_title:"Локальный MCP NX809J",
    toolchain_mcp_body:"MCP выполняет фиксированные запросы только для чтения и одну 8-секундную трассировку Perfetto с согласия пользователя. Он подписывает данные на компьютере и отправляет их в Hub; произвольная root-оболочка и загрузка модулей недоступны."
  });
  Object.assign(messages["zh-CN"], {
    mcp_title2:"通过 MCP 记录。",
    mcp_data_flow:"本地 MCP 通过 ADB/root 采集，在电脑上签名并将证据发送到 Hub；网站显示已保存的事件。",
    mcp_remote_status:"Hub /mcp：代理查询和签名提交。",
    mcp_status_checking:"Hub /mcp：正在检查…",
    mcp_status_online:"Hub /mcp：在线 · 每分钟 {requests} 次 · 已启用签名提交",
    mcp_status_offline:"Hub /mcp：离线 · 远程 MCP 已禁用",
    toolchain_mcp_title:"本地 NX809J MCP",
      toolchain_mcp_body:"MCP 仅执行固定的只读查询，并在用户同意后采集一次 8 秒 Perfetto 跟踪。证据在电脑上签名后发送到 Hub；不提供任意 root shell，也不加载模块。"
  });
  Object.assign(messages.ja, {
    mcp_title2:"MCPで記録。",
    mcp_data_flow:"ローカルMCPがADB/rootで収集し、PCで署名してHubへ送信します。サイトは保存済みイベントを表示します。",
    mcp_remote_status:"Hub /mcp：エージェント照会と署名付き送信。",
    mcp_status_checking:"Hub /mcp：確認中…",
    mcp_status_online:"Hub /mcp：オンライン · {requests}件/分 · 署名送信有効",
    mcp_status_offline:"Hub /mcp：オフライン · リモートMCP無効",
    toolchain_mcp_title:"ローカル NX809J MCP",
      toolchain_mcp_body:"MCPは固定の読み取り専用クエリと、同意を得た8秒間のPerfettoトレースを使用します。証拠はPCで署名してHubへ送信します。任意のrootシェルやモジュール読み込みは提供しません。"
  });
  Object.assign(messages.de, {
    mcp_title2:"ÜBER MCP ERFASSEN.",
    mcp_data_flow:"Das lokale MCP sammelt per ADB/root, signiert am Computer und sendet Belege an den Hub; die Website zeigt gespeicherte Ereignisse.",
    mcp_remote_status:"Hub /mcp: Agentenabfragen und signierte Einreichungen.",
    mcp_status_checking:"Hub /mcp: wird geprüft…",
    mcp_status_online:"Hub /mcp: online · {requests} Anfragen/Min. · signierte Einreichungen aktiv",
    mcp_status_offline:"Hub /mcp: offline · Remote-MCP deaktiviert",
    toolchain_mcp_title:"Lokales NX809J MCP",
      toolchain_mcp_body:"Das MCP nutzt feste Nur-Lese-Abfragen und einen mit Zustimmung erstellten Perfetto-Trace von 8 Sekunden. Es signiert Nachweise am Computer und sendet sie an den Hub; es bietet keine beliebige Root-Shell und lädt keine Module."
  });
  Object.assign(messages.fr, {
    mcp_title2:"ENREGISTRER PAR MCP.",
    mcp_data_flow:"Le MCP local collecte via ADB/root, signe sur l’ordinateur et envoie les preuves au Hub ; le site affiche les événements enregistrés.",
    mcp_remote_status:"Hub /mcp : requêtes d’agents et envois signés.",
    mcp_status_checking:"Hub /mcp : vérification…",
    mcp_status_online:"Hub /mcp : en ligne · {requests} req/min · envoi signé actif",
    mcp_status_offline:"Hub /mcp : hors ligne · MCP distant désactivé",
    toolchain_mcp_title:"MCP local NX809J",
      toolchain_mcp_body:"Le MCP utilise des requêtes fixes en lecture seule et une trace Perfetto de 8 secondes avec consentement. Il signe les preuves sur l’ordinateur et les envoie au Hub ; il n’expose pas de shell root arbitraire et ne charge aucun module."
  });
  Object.assign(messages.ko, {
    mcp_title2:"MCP로 기록하세요.",
    mcp_data_flow:"로컬 MCP가 ADB/root로 수집하고 컴퓨터에서 서명해 Hub로 보냅니다. 사이트는 저장된 이벤트를 표시합니다.",
    mcp_remote_status:"Hub /mcp: 에이전트 조회와 서명 제출.",
    mcp_status_checking:"Hub /mcp: 확인 중…",
    mcp_status_online:"Hub /mcp: 온라인 · 분당 {requests}회 · 서명 제출 사용 가능",
    mcp_status_offline:"Hub /mcp: 오프라인 · 원격 MCP 비활성화",
    toolchain_mcp_title:"로컬 NX809J MCP",
      toolchain_mcp_body:"MCP는 고정된 읽기 전용 조회와 동의를 받은 8초 Perfetto 추적만 사용합니다. 컴퓨터에서 증거에 서명해 Hub로 보내며, 임의 root 셸을 제공하거나 모듈을 로드하지 않습니다."
  });

  const sourceLinkMessages = {
    "pt-BR": { mcp_source:"CÓDIGO MCP", build_source:"GUIA DE INSTALAÇÃO", rom_source:"ROM USERDEBUG" },
    en: { mcp_source:"MCP SOURCE", build_source:"SETUP GUIDE", rom_source:"USERDEBUG ROM" },
    es: { mcp_source:"CÓDIGO MCP", build_source:"GUÍA DE INSTALACIÓN", rom_source:"ROM USERDEBUG" },
    ru: { mcp_source:"ИСХОДНЫЙ КОД MCP", build_source:"РУКОВОДСТВО ПО УСТАНОВКЕ", rom_source:"ROM USERDEBUG" },
    "zh-CN": { mcp_source:"MCP 源码", build_source:"安装指南", rom_source:"USERDEBUG ROM" },
    ja: { mcp_source:"MCP ソース", build_source:"セットアップ手順", rom_source:"USERDEBUG ROM" },
    de: { mcp_source:"MCP-QUELLCODE", build_source:"EINRICHTUNGSANLEITUNG", rom_source:"USERDEBUG-ROM" },
    fr: { mcp_source:"SOURCE MCP", build_source:"GUIDE D’INSTALLATION", rom_source:"ROM USERDEBUG" },
    ko: { mcp_source:"MCP 소스", build_source:"설치 안내", rom_source:"USERDEBUG ROM" }
  };

  const sourceLabels = {
    "pt-BR": { clean:"ÁRVORE LIMPA", dirty:"ÁRVORE ALTERADA · {count} ITENS", imported:"IMPORTADO", empty:"sem importação", waiting:"AGUARDANDO SNAPSHOT", kernel:"KERNEL", target:"ALVO", sourceSet:"CONJUNTO-FONTE", files:"ARQUIVOS", legacy:"MAPAS LEGADOS" },
    en: { clean:"CLEAN TREE", dirty:"DIRTY TREE · {count} ITEMS", imported:"IMPORTED", empty:"no import", waiting:"AWAITING SNAPSHOT", kernel:"KERNEL", target:"TARGET", sourceSet:"SOURCE SET", files:"FILES", legacy:"LEGACY MAPS" },
    es: { clean:"ÁRBOL LIMPIO", dirty:"ÁRBOL MODIFICADO · {count} ELEMENTOS", imported:"IMPORTADO", empty:"sin importación", waiting:"ESPERANDO SNAPSHOT", kernel:"KERNEL", target:"OBJETIVO", sourceSet:"CONJUNTO FUENTE", files:"ARCHIVOS", legacy:"MAPAS ANTERIORES" },
    ru: { clean:"ЧИСТОЕ ДЕРЕВО", dirty:"ИЗМЕНЁННОЕ ДЕРЕВО · {count} ЭЛЕМЕНТОВ", imported:"ИМПОРТ", empty:"нет импорта", waiting:"ОЖИДАЕТСЯ SNAPSHOT", kernel:"ЯДРО", target:"ЦЕЛЬ", sourceSet:"НАБОР ИСХОДНИКОВ", files:"ФАЙЛОВ", legacy:"СТАРЫЕ КАРТЫ" },
    "zh-CN": { clean:"工作区干净", dirty:"工作区有改动 · {count} 项", imported:"导入于", empty:"尚未导入", waiting:"等待快照", kernel:"内核", target:"目标", sourceSet:"源码集", files:"个文件", legacy:"旧映射" },
    ja: { clean:"クリーンな作業ツリー", dirty:"変更あり · {count} 項目", imported:"インポート", empty:"未インポート", waiting:"スナップショット待ち", kernel:"カーネル", target:"対象", sourceSet:"ソースセット", files:"ファイル", legacy:"旧マップ" },
    de: { clean:"SAUBERER ARBEITSBAUM", dirty:"GEÄNDERTER BAUM · {count} ELEMENTE", imported:"IMPORTIERT", empty:"kein Import", waiting:"SNAPSHOT AUSSTEHEND", kernel:"KERNEL", target:"ZIEL", sourceSet:"QUELLENSET", files:"DATEIEN", legacy:"ALTE MAPS" },
    fr: { clean:"ARBRE PROPRE", dirty:"ARBRE MODIFIÉ · {count} ÉLÉMENTS", imported:"IMPORTÉ", empty:"aucun import", waiting:"EN ATTENTE DU SNAPSHOT", kernel:"NOYAU", target:"CIBLE", sourceSet:"ENSEMBLE SOURCE", files:"FICHIERS", legacy:"ANCIENNES CARTES" },
    ko: { clean:"작업 트리 깨끗함", dirty:"작업 트리 변경됨 · {count}개 항목", imported:"가져온 날짜", empty:"가져오기 없음", waiting:"스냅샷 대기 중", kernel:"커널", target:"대상", sourceSet:"소스 집합", files:"개 파일", legacy:"이전 맵" }
  };
  const aliases = { pt:"pt-BR", en:"en", es:"es", ru:"ru", zh:"zh-CN", ja:"ja", de:"de", fr:"fr", ko:"ko" };
  const preferred = navigator.languages?.length ? navigator.languages : [navigator.language || "en"];
  let locale = "en";
  for (const candidate of preferred) {
    const primary = String(candidate).toLowerCase().split("-")[0];
    if (aliases[primary]) { locale = aliases[primary]; break; }
  }
  const table = messages[locale] || messages.en;
  const translate = (key, values = {}) => {
    let value = table[key] ?? agentPresenceMessages[locale]?.[key] ?? agentPresenceMessages.en[key] ?? sourceLinkMessages[locale]?.[key] ?? toolchainMessages[locale]?.[key] ?? advancedToolchainMessages[locale]?.[key] ?? guideMessages[locale]?.[key] ?? guideMessages.en[key] ?? advancedToolchainMessages.en[key] ?? toolchainMessages.en[key] ?? progressMessages[locale]?.[key] ?? progressMessages.en[key] ?? messages.en[key] ?? key;
    for (const [name, replacement] of Object.entries(values)) value = value.replaceAll(`{${name}}`, String(replacement));
    return value;
  };

  document.documentElement.lang = locale;
  document.title = `NX809J Driver Lab — ${translate("hero_eyebrow")}`;
  document.querySelectorAll("[data-i18n]").forEach(element => {
    const value = translate(element.dataset.i18n);
    if (value.includes("<br>") || value.includes("<b>")) element.innerHTML = value;
    else element.textContent = value;
  });
  document.querySelectorAll("[data-i18n-aria]").forEach(element => element.setAttribute("aria-label", translate(element.dataset.i18nAria)));
  document.querySelectorAll("[data-i18n-placeholder]").forEach(element => element.setAttribute("placeholder", translate(element.dataset.i18nPlaceholder)));
  document.querySelectorAll("[data-i18n-content]").forEach(element => element.setAttribute("content", translate(element.dataset.i18nContent)));
  window.NXLabLocale = { locale, translate, source: sourceLabels[locale] || sourceLabels.en };
})();
