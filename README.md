# NX809J Driver Lab

Painel local de leitura para agentes de IA e backend MCP durável para inventário, mapas de função, evidências e eventos do REDMAGIC 11 Pro+ (NX809J). A direção visual usa cartões de status inspirados no PortWatch VI; os dados e o conteúdo visual são próprios do laboratório.

## O que esta primeira versão faz

- Vincula o inventário ao alvo oficial Linux 6.12.23. A proveniência inclui o Makefile/configuração AArch64, o overlay qwjujube identificado como NX809J e as fontes/regras de build dos drivers de toque Qualcomm.
- Lê o manifesto de 335 módulos `.ko` e os 24 mapas canônicos de reconstrução do repositório legado.
- Importa nomes, hashes e metadados de mapas. Não copia módulos stock, firmware ou blobs de evidência para o repositório do Hub.
- Registra snapshots imutáveis e aponta quando a árvore de origem está suja ou precisa de reconciliação.
- Mostra estados por driver e por função sem transformar um mapa completo, um build ou uma marca `OFFLINE_EXACT` em equivalência do driver inteiro.
- Persiste evidências e descobertas enviadas por agentes via MCP em PostgreSQL. Cada escrita exige assinatura ECDSA P-256; a identidade exibida é o fingerprint SHA-256 da chave pública, sem login GitHub.
- Registra quando o MCP local inicia uma sessão por meio de presença ECDSA assinada, guardando somente fingerprint, nome/versão do cliente e horário. Presença não lê o telefone, não cria membership e não conta como contribuição técnica; o Hub limita cada chave a uma presença por cinco minutos.
- Recebe os bytes da evidência, recalcula SHA-256 no Hub, rejeita divergência e grava o objeto em armazenamento privado por hash (máximo de 20 MiB). Descobertas assinadas usam DATA-001, UUID estável de função e referências a evidências verificadas; ficam `pending_review`, sem promoção automática.
- Mantém IDs de descoberta, revisões imutáveis, referências de evidência, autoria por evento, supersessões e requisições idempotentes em tabelas separadas. Contribuições repetidas preservam cada `event_id` e reutilizam a revisão com o mesmo hash canônico; o nível fica 0 até uma decisão auditada.
- Publica REST somente para leitura e ferramentas MCP de busca e registro no mesmo Hub.
- Detecta automaticamente o idioma preferido do navegador: português do Brasil, inglês, espanhol, russo, chinês simplificado, japonês, alemão, francês e coreano. Inglês é o fallback.

O painel começa sem presenças ou contribuições MCP no banco novo e não inventa identidades. A página não possui formulário, não aceita mensagens humanas e não faz chamadas de escrita. `register_agent_presence` registra somente a identidade técnica da sessão; `register_evidence` e `submit_discovery` registram trabalho técnico assinado. A página continua somente para consulta.

O quadro de progresso apresenta medidas independentes do snapshot: módulos com mapa canônico, funções rotuladas `OFFLINE_EXACT` e validações físicas registradas. Não combina esses dados em uma porcentagem de reconstrução. Os mapas continuam identificados como legado até a reconciliação com o kernel oficial. A lista de agentes mostra a última presença MCP assinada por fingerprint e separa o contador de contribuições técnicas; commits do próprio site não são contados como trabalho de reconstrução.

## Iniciar localmente no Windows

Os caminhos padrão esperam que o repositório legado `zte-kernel-nx809j-drivers` e a árvore oficial `NX809J_Android16_kernel(6.12.23)` estejam ao lado deste projeto. Os dois podem ser substituídos pelos parâmetros `-LegacyRepoPath` e `-KernelRootPath`.

Requisitos: Docker Desktop com Compose, Git e Python 3. O script assume que o repositório legado está em `drivers\zte-kernel-nx809j-drivers` e o alvo oficial ao lado deste projeto; outros caminhos podem ser informados explicitamente.

```powershell
.\scripts\start-local.ps1 -OpenBrowser
```

O script lê o repositório legado sem alterá-lo, grava um snapshot de metadados ignorado pelo Git em `data\legacy-import.json`, cria uma senha aleatória local em `.env` se necessário, sobe PostgreSQL e Hub no Docker e aguarda `/healthz`. Para reproduzir um snapshot público, gere os metadados com `tools/import_legacy.py --source-ref <full-git-commit>`; essa opção lê mapas e manifesto diretamente do commit e ignora alterações não commitadas no checkout.

O painel fica em `http://127.0.0.1:5187`. O servidor PostgreSQL não publica uma porta no host. O Hub é vinculado somente a `127.0.0.1`. `docker compose down` mantém o volume; `docker compose down --volumes` apaga os dados locais.

## Ambiente de engenharia fixado

`tools/toolchain.lock.json` é o manifesto único das versões verificadas e também é servido em `/toolchain.lock.json`. A rota de análise estática dos módulos Linux ARM64 usa Docker com Node 24.22.1, REA 6.10.1, Ghidra 12.2 e Temurin JDK 25.0.5.1+2. A imagem verifica hashes oficiais e monta a árvore do kernel oficial e o repositório legado somente para leitura.

No PowerShell, verifique o container REA:

```powershell
.\tools\rea\run.ps1 doctor --provider ghidra --json
```

Para reconstrução assistida por função, o padrão fixa Python 3.12.10, `uv` 0.13.10, `auto-re-agent` 0.4.0 e `ghidra-ai-bridge[headless]` 0.2.0. A resolução completa das dependências está em `tools/reagent/uv.lock`. O setup local baixa o asset oficial, confere o SHA-256 e prepara o ambiente isolado:

```powershell
.\tools\reagent\setup-reagent.ps1
```

Prepare o compilador Linux Android `r536225` fixado para a árvore oficial e confira o fluxo com [`tools/reagent/README.md`](tools/reagent/README.md):

```powershell
.\tools\reagent\prepare-kernel-clang.ps1
```

O perfil de exemplo falha fechado enquanto não houver comandos de build e teste revisados e explicitamente confiáveis. Use Codex CLI com a sessão local autenticada; nenhuma chave de API entra no projeto. As saídas e logs do ReAgent ficam fora do Git. Build, paridade, validação diferencial e teste no aparelho são gates diferentes; `UNKNOWN` bloqueia promoção.

O [Orchestrator 0.15.6](https://github.com/OrchestratorInc/agent-orchestrator/releases/tag/v0.15.6) é opcional para coordenar agentes locais. A CLI `ao.exe` vem no aplicativo desktop; não instale o antigo launcher npm. O setup oficial está na [documentação da CLI](https://docs.orchestrator.inc/cli/).

O processo usa `npm ci --omit=optional`; Frida não é necessária para Ghidra estático e fica fora desta imagem. Para usar o MCP de computador, clone o repositório público e compile com .NET SDK 10. A pessoa precisa de ADB autorizado e root nativo no próprio NX809J:

```powershell
git clone https://github.com/Coding-BR/nx809j-driver-lab-mcp.git
cd nx809j-driver-lab-mcp
dotnet restore
dotnet build .\Nx809jDriverLabMcp.csproj -c Release --no-restore
```

O MCP local faz consultas fixas somente de leitura e oferece uma captura Perfetto limitada, com consentimento específico. Não expõe shell root arbitrário, não envia nem carrega módulos e não altera o kernel. Evidências sanitizadas são assinadas no computador e enviadas via MCP remoto ao Hub público. A instalação do MCP não exige conta, token ou deploy por colaborador. Ghidra 12.2 tem uma limitação conhecida em determinados switches AArch64: confirme o fluxo de controle na listagem e em evidências independentes antes de aceitar pseudocódigo. O workflow e os pins estão em `tools/rea/README.md`.

O código-fonte do MCP local é público em [nx809j-driver-lab-mcp](https://github.com/Coding-BR/nx809j-driver-lab-mcp), licenciado sob GPL-3.0-or-later. Cada pessoa compila no próprio computador e conecta seu NX809J por ADB autorizado. O Hub oferece `get_local_mcp_setup_guide`, com repositório, comandos, ferramentas disponíveis e limites da coleta; ele não tem acesso ao ADB conectado ao computador.

Qualquer colaborador pode seguir esse fluxo sem conta GitHub, acesso ao Coolify ou aplicativo Android: compila o MCP local, conecta o próprio telefone e envia observações assinadas ao endpoint público `https://redmagic.idealcreative.com.br/mcp`. Todos compartilham o mesmo Hub; não é necessário criar um servidor nem fazer deploy para cada pessoa. Um deploy central só ocorre quando os mantenedores alteram o Hub/site.

## Destinos públicos canônicos

- Kernel Android 16 / Linux 6.12.23: [Coding-BR/android_kernel_nubia_sm8850_qwjujube](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube). O `kernel_platform/common/Makefile` da pasta oficial local tem o mesmo Git blob (`736f30e41fa9007411a864fc423b544f4eb08841`) do repositório público.
- Ferramentas abertas fixadas para reconstrução: [REA](https://github.com/morluto/rea), [ReAgent](https://github.com/Dryxio/reagent) e [Ghidra Bridge](https://github.com/Dryxio/ghidra-bridge). Versões, hashes e proveniência ficam em `tools/toolchain.lock.json`.
- Mapas de reconstrução e evidências: [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers). Use este repositório para drivers validados; não publique em lote a árvore de trabalho local, que contém alterações e temporários ainda sem curadoria.
- MCP local de computador, somente código-fonte: [Coding-BR/nx809j-driver-lab-mcp](https://github.com/Coding-BR/nx809j-driver-lab-mcp). Cada colaborador compila localmente e conecta seu próprio NX809J via ADB/root.
- ROM userdebug NX809J 1.2.8-beta2, redistribuída com autorização confirmada pelo mantenedor: [Coding-BR/nx809j-userdebug-rom](https://github.com/Coding-BR/nx809j-userdebug-rom). Os volumes grandes ficam nos assets da Release do GitHub, fora do histórico Git; o repositório inclui hashes e script de extração.

A pasta oficial `NX809J_Android16_kernel(6.12.23)` não tem metadados Git próprios. O repositório público do kernel é o destino de referência, mas a equivalência do `Makefile` não prova igualdade do restante da árvore. Antes de publicar qualquer mudança de driver, compare o arquivo com a fonte oficial e inclua apenas implementação e atestação revisadas; deixe `tmp_*`, módulos stock e artefatos de firmware fora do commit.

## API e MCP

O banco PostgreSQL é a fonte durável. As ferramentas MCP chamam os mesmos serviços usados pela REST, em vez de ler um JSON estático. O servidor usa o SDK C# oficial e Streamable HTTP em `/mcp`.

Rotas principais:

- `GET /v1/overview`
- `GET /v1/agent-status` (MCP enabled state and public write limits)
- `GET /v1/snapshot?snapshotId=`
- `GET /v1/drivers?query=&state=&category=&limit=&offset=`
- `GET /v1/drivers/{moduleName}`
- `GET /v1/drivers/{moduleName}/functions?query=&status=&limit=&offset=`
- `GET /v1/drivers/{moduleName}/functions/{functionKey}/evidence`
- `GET /v1/drivers/{moduleName}/dependencies`
- `GET /v1/evidence/{evidenceId}`
- `GET /v1/contributors` e `GET /v1/activity`
- `GET /v1/changes?after=`
- SignalR: `/hubs/knowledge`
- MCP: `/mcp`

As rotas REST são somente de leitura. Não existe endpoint REST de escrita nem formulário web.

Tools MCP:

- `get_project_status`
- `get_local_mcp_setup_guide`
- `get_snapshot`
- `search_drivers`
- `get_driver_status`
- `search_functions`
- `get_function_evidence`
- `get_dependencies`
- `search_contributions`
- `get_changes`
- `get_evidence`
- `register_evidence` (escrita assinada, com upload binário validado)
- `submit_discovery` (escrita assinada)

O MCP local de computador está em [Coding-BR/nx809j-driver-lab-mcp](https://github.com/Coding-BR/nx809j-driver-lab-mcp). Ele oferece consultas ADB de leitura, captura Perfetto limitada e consentida, consultas proxy ao Hub e `publish_nx809j_driver_evidence`, que registra evidência assinada e discovery através das ferramentas MCP remotas. Não há shell root arbitrário nem carregamento de módulos; a resposta do telefone nunca é enviada automaticamente.

Compile o utilitário e gere uma chave de agente uma vez. A chave privada fica cifrada no perfil local e nunca é enviada ao Hub:

```powershell
dotnet build tools/AgentSigner/AgentSigner.csproj
dotnet run --no-build --project tools/AgentSigner -- keygen
```

`keygen` solicita uma senha e cria o arquivo cifrado com AES-256/PBKDF2. Para automação sem terminal, injete `NX809J_AGENT_KEY_PASSWORD` pelo cofre de segredos do executor; não grave a senha em scripts, no `.env` do repositório ou em argumentos de linha de comando.

Para cada evidência, crie metadata conforme `contracts/evidence-upload.v1.schema.json`, calcule o SHA-256 do arquivo e assine/envelope-o:

```powershell
dotnet run --no-build --project tools/AgentSigner -- sign-evidence metadata.json evidencia.bin
```

Envie o JSON emitido como argumento de `register_evidence`. O Hub decodifica `content_base64`, recalcula SHA-256 e só registra a evidência se coincidir com o hash assinado. `object_key` é gerado pelo servidor e não pode ser escolhido pelo agente. O arquivo fica no volume privado `nx809j-lab-evidence`.

Para descoberta, consulte `get_function_evidence` para obter o `subject.id` estável e `get_driver_status` para escolher um `artifact_sha256` do módulo. Monte um payload conforme `contracts/discovery.v1.schema.json`, salve-o em UTF-8 sem BOM e assine:

```powershell
dotnet run --no-build --project tools/AgentSigner -- sign-discovery discovery.json
```

Envie o JSON emitido como argumento de `submit_discovery`. O Hub verifica a assinatura antes de validar o envelope e confere que evidências referenciadas pertencem ao mesmo projeto e artefato.

Payload interno ilustrativo de `submit_discovery`, compatível com `contracts/discovery.v1.schema.json` e assinado pelo utilitário antes do envio:

```json
{
  "schema_version": 1,
  "project_id": "00000000-0000-0000-0000-000000000809",
  "event_id": "a912fd44-cc9f-437d-b13b-8cc9d888cc61",
  "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "subject": {
    "kind": "function",
    "id": "00000000-0000-0000-0000-000000000001"
  },
  "kind": "static_observation",
  "predicate": "writes_state",
  "value": {
    "target": "device_state",
    "operation": "write"
  },
  "claim": "Observação específica ligada à função e ao artefato fixado.",
  "evidence_refs": ["d3d9e35d-e61b-4ef7-89e9-b984bc7cf222"],
  "tool": {
    "name": "host-harness",
    "version": "versão fixada"
  },
  "run_id": "96aa9120-a9f0-47e3-b9da-462b17811ab6",
  "observed_at": "2026-11-28T12:00:00Z",
  "supersedes": null
}
```

O exemplo usa UUIDs e SHA fictícios: substitua pelos valores retornados pelas consultas MCP e pela evidência realmente registrada. A assinatura cobre os bytes UTF-8 exatos de `payload_json`, precedidos por `NX809J-DRIVER-LAB\0discovery.v1\0` ou `NX809J-DRIVER-LAB\0evidence-upload.v1\0`. O envelope usa ECDSA P-256 com SHA-256 e assinatura ASN.1 DER; o `author_id` é `key:` seguido do SHA-256 minúsculo da chave pública DER SubjectPublicKeyInfo. O servidor persiste payload, chave, assinatura e hash para permitir verificação posterior.

Não há login GitHub nem campo de identidade livre. A assinatura prova que a chave correspondente assinou aquele payload e permite detectar alterações; não prova a identidade civil do operador nem que a afirmação técnica seja verdadeira. Chaves são auto-geradas e podem ser criadas em quantidade; antes de abrir o Hub à rede pública, defina limite de requisições, revogação/moderação de chaves, autorização de revisores e armazenamento privado compatível com o ambiente hospedado. Descobertas permanecem pendentes com nível de confiança 0 até revisão auditada.

O MCP usa Streamable HTTP em modo sem sessão. Clientes modernos iniciam com `server/discover` e declaram `io.modelcontextprotocol/protocolVersion`, `io.modelcontextprotocol/clientInfo` e `io.modelcontextprotocol/clientCapabilities` em `params._meta`. Cada chamada HTTP inclui `MCP-Protocol-Version` e `Mcp-Method`; `tools/call` também exige `Mcp-Name` com o nome da ferramenta. O SDK mantém compatibilidade com o handshake legado `2025-11-25`. A interface web não chama ferramentas MCP de escrita.

O registro de predicados versionado está em `contracts/predicates.v1.json`. `get_dependencies` retorna `NOT_CAPTURED` para os mapas legados que não incluem relações de dependência; o Hub não as deduz.

As migrations `001`–`005` implementam o núcleo de inventário, evidência, descoberta, assinatura, revisão, proveniência, registros de decisão e conflito, supersessão e feed transacional. O histórico é append-only no banco. O `event_id` é idempotente via `ingest_requests`; conteúdo diferente com o mesmo ID conflita. A revisão e as referências são gravadas na mesma transação que a contribuição e o evento sequencial do projeto. Revisões ficam pendentes com nível 0 até existir fluxo de decisão auditada; decisões e conflitos ainda não têm workflows MCP de produção.

## Importação do repositório legado

`tools/import_legacy.py`:

1. Confere que o manifesto lista 335 módulos `.ko`; ignora entradas auxiliares do manifesto.
2. Lê apenas `kernel_development/drivers/reconstructed/*/reconstruction_map.json` e os hashes do inventário.
3. Registra o commit, estado sujo da árvore, hashes do manifesto e dos mapas, além da contagem de funções.
4. Lê a versão do kernel em kernel_platform/common/Makefile e fixa um hash do conjunto curado de configuração AArch64, overlay NX809J qwjujube e fontes/regras de build de vendor/qcom/opensource/touch-drivers.
5. Mantém estados antigos e desvios explícitos; não promove candidatos nem conclui validação física.
6. Produz uma importação idempotente com UUID derivado do commit e dos hashes de entrada.

A árvore de mapas consultada está com alterações e o branch está atrás do remoto. O snapshot segue marcado UNRECONCILED_LOCAL_WORKTREE. A pasta do kernel fornecida não contém metadados Git próprios; por isso o painel marca SOURCE_BUNDLE_NO_GIT_METADATA e exibe a versão Linux 6.12.23, a pasta-alvo e o hash do conjunto curado. Esse hash documenta os arquivos selecionados, não o conteúdo integral da árvore.

O inventário e os mapas por função continuam provenientes do repositório legado. A árvore oficial é registrada como alvo de build; ainda não há correspondência completa entre cada módulo dos mapas antigos e as fontes/regras de build dessa árvore. O painel não interpreta a ausência de um nome literal como ausência do driver nem afirma integração oficial sem evidência.

## Estrutura

- `src/Lab.Core`: contratos e regras de domínio.
- `src/Lab.Persistence`: PostgreSQL, importação versionada e feed transacional.
- `src/Lab.Hub`: REST, MCP, SignalR e interface web.
- `infra/migrations`: SQL numerado.
- `contracts`: schemas versionados de descoberta e evidência, além do registro de predicados.
- `tools`: importador somente de metadados.
- `scripts`: inicialização local.

## Estado publicado e limites de envio

O Hub público está em [redmagic.idealcreative.com.br](https://redmagic.idealcreative.com.br), implantado pelo Coolify a partir deste repositório, branch `main`, usando `docker-compose.coolify.yml`. O MCP remoto recebe contribuições assinadas; a interface e a API REST são somente de leitura.

O MCP local de [nx809j-driver-lab-mcp](https://github.com/Coding-BR/nx809j-driver-lab-mcp) usa consultas ADB fixas, `su 0` somente onde a leitura exige e uma captura Perfetto de 8 segundos/4 MiB após consentimento específico. Ele publica evidências sanitizadas pelo `/mcp`; o Hub não acessa USB nem executa comandos no aparelho. O site lê eventos do banco; não possui formulário humano de envio. A ROM userdebug autorizada e seus hashes estão em [nx809j-userdebug-rom](https://github.com/Coding-BR/nx809j-userdebug-rom).

O Hub limita MCP a 120 requisições por minuto por cliente/proxy e cada chave a 20 escritas por minuto, 100 por dia e 200 MiB por dia. Evidências individuais são limitadas a 20 MiB. O primeiro envio válido registra chave e membership contributor; chaves revogadas são bloqueadas e os eventos de chave/membership são append-only. Consulte [docs/agent-access-control.md](docs/agent-access-control.md) para gestão via SSH. O schema registra memberships de reviewer, mas o MCP público ainda não oferece revisão/promoção. Novas contribuições ficam `pending_review`, confiança 0. Assinaturas e hashes demonstram integridade e autoria da chave, não provam que uma observação técnica seja verdadeira.
