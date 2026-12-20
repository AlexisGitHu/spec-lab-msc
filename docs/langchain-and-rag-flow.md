# How LangChain, RAG, and the workflow fit together

This guide follows the implementation in `src/`. The important distinction is that LangChain
provides the model, prompt, message, tool, document, splitter, and vector-store interfaces, while
ordinary Python code in this project coordinates most of the workflow. There is no single
automatic LangChain “RAG chain” that handles everything.

## At a glance

```mermaid
flowchart TD
    U[User message] --> D[LLM: detect requested phase]
    D --> G{Python validates transition}
    G -->|No phase change| C[Chat prompt for current phase]
    C -->|Technical phase only| T{LLM requests corpus tool?}
    T -->|No| A[Stream answer]
    T -->|Yes| Q[Python validates and executes search]
    Q --> R[Chroma returns source-tagged chunks]
    R --> M[LLM writes answer using tool result]
    M --> S[Python appends source references]
    G -->|Move into technical-document generation| X[LLM extracts technologies and search queries]
    X --> V[Python builds bounded query list]
    V --> R2[Chroma retrieval, selection, and context formatting]
    R2 --> J[LLM returns DocumentoTecnico JSON]
    J --> P[Pydantic validation and source filtering]
    P --> MD[Python exports Markdown]
```

The chat-tool route and the document-generation route both use the same session-specific Chroma
collection, but they decide what to search in different ways.

## 1. Configuration and model clients

`src/entorno.py` loads the project-root `.env` before other modules read settings. Existing
environment variables take precedence. It also supplies shared HTTP clients and the configured
TLS certificate behavior.

The chat model is a LangChain `ChatOpenAI` client. In the Streamlit flow, each session supplies
the official OpenAI API URL and key before indexing; the same values are passed to chat
afterward. The user selects a chat model in the sidebar. `src/cadenas.py` configures the model,
temperature, timeout, retry count, and HTTP clients. The client explicitly disables the
Responses API and sets `reasoning_effort="none"`. Requests have a 120-second timeout and one
client retry.

Embeddings use a separate endpoint. `EmbeddingsQwen` subclasses LangChain's `OpenAIEmbeddings`
and prefixes query text with the configured Qwen instruction:

```text
Instruct: <configured instruction>
Query:<search text>
```

Documents are embedded without that query instruction. The Chroma collection is opened with a
LangChain `Chroma` vector-store wrapper around a persistent Chroma client. The collection name,
database path, embedding endpoint/model, search count, coverage threshold, and retrieval limits
are configurable in `src/rag.py`. Its module-level endpoint/model defaults are used by direct or
command-line calls; the interactive app passes the session's URL, key, and embedding model
explicitly to avoid changing process-global credentials.

The interactive OpenAI flow passes an empty query instruction, so it does not add the Qwen
`Instruct:`/`Query:` prefix. The module-level instruction remains available for direct calls that
use Qwen. The main defaults for those direct calls are:

| Setting | Default | Purpose |
| --- | --- | --- |
| `CHROMA_DB_PATH` | `chroma_db` | Persistent database directory |
| `COLLECTION_NAME` | `speclab` | Chroma collection |
| `EMBEDDINGS_BASE_URL` | `http://localhost:8080/v1` | OpenAI-compatible embedding endpoint |
| `EMBEDDINGS_MODEL` | `Qwen/Qwen3-Embedding-8B` | Embedding model |
| `SEARCH_K` | `4` | Nearest chunks returned per search |
| `BATCH_SIZE` | `16` | Indexing batch size |
| `RAG_MAX_CONSULTAS` | `24` | Query limit for document retrieval |
| `RAG_MAX_FRAGMENTOS` | `40` | Maximum selected chunks for document context |
| `RAG_UMBRAL_COBERTURA` | `0.5` | Relevance threshold used for topic coverage |

## 2. How Markdown becomes Chroma documents

The indexer in `src/indexador.py` does not split a Markdown file as one undifferentiated string:

1. `UnstructuredMarkdownLoader(mode="elements")` loads each file into typed elements.
2. Each element categorized as `Title` starts a section. The first title is also used as the
   document title. Text elements are grouped under the current section.
3. Each section's text is passed to LangChain's `RecursiveCharacterTextSplitter`.
4. Each resulting chunk becomes a LangChain `Document`, with provenance metadata.

The current splitter defaults are **1,000 characters per chunk** and **150 characters of
overlap**. It tries these separators in order: blank line, newline, sentence-space (`". "`),
space, and finally individual characters. The splitter therefore prefers natural text boundaries
but can split further when a section is too long. Overlap is between chunks of the same section;
the indexer does not intentionally blend the end of one titled section with the next section.

Each `Document` stores the text as `title > section` followed by the chunk. Its metadata includes
the corpus-relative source path, area, title, section, fragment number, and stable
`source#number` fragment ID. That metadata is what lets retrieval later report citations.

The indexer uses LangChain `Chroma.add_documents()` in batches (16 by default) and supplies those
stable IDs. It configures cosine distance for the collection. The app first asks each browser
session for an OpenAI API URL and key, then indexes before showing the chat. Each session gets its
own Chroma collection and passes the same URL/key to the chat client. The URL is restricted to
OpenAI's HTTPS API host so a visitor cannot make the server send their key to an arbitrary host.
The embedding model ID is requested separately because chat and embedding models have different
IDs. For this OpenAI path, query instructions are disabled.

Collections are isolated by session, so users with different embedding settings cannot search
vectors created by another session's model. A new session indexes again and can incur another
embedding charge; the implementation does not yet garbage-collect collections left by closed
sessions.

## 3. Two ways the app searches the corpus

### A. Conversational tool calling

The chat uses a `ChatPromptTemplate` selected for the current phase. `MessagesPlaceholder`
inserts the conversation history, and the current user message is added as a human message.

In the **technical** phase only, the app offers the model the
`buscar_documentacion_tecnica` tool through LangChain's `llm.bind_tools(...)`. Its name,
description, and `consulta` argument tell the model when and how to ask for a search. The
function body itself is deliberately not the executor: it raises if called directly. The app
handles the returned tool call in Python.

The sequence is:

1. The bound model streams its first response. LangChain returns `AIMessageChunk`s; the app
   accumulates them into a complete assistant message while displaying visible text.
2. If the completed message contains no tool calls, that text is the answer and there was no
   corpus lookup.
3. If it contains a tool call, Python checks that the tool name is expected and that `consulta`
   is a non-empty string. It handles at most three calls per turn.
4. Python calls `rag.buscar_fragmentos()` itself. This runs Chroma similarity search and formats
   each returned chunk with `[Fuente: ... | Sección: ...]`.
5. Python constructs a LangChain `AIMessage` containing the tool call and a `ToolMessage` for
   each result, preserving each tool-call ID. It calls the model again **without tools** so the
   model can compose its final answer from the retrieved material.
6. The app appends source paths and sections from the actual returned `Document` metadata to the
   visible answer. The model is told not to invent citations; Python, not the model, writes the
   citation block.

So, in this route, the LLM formulates a search query in its tool call. Python validates and
executes that exact query; the app does not run another LLM to rewrite it.

### B. Retrieval for the technical document

This route does use an explicit LLM step to generate search queries, but it does so before
retrieval:

1. The app gives the PRD and the user's technical preferences to
   `extraer_tecnologias()`.
2. A structured-output call returns technologies, their decision status, up to four
   self-contained searches per technology, and up to four integration searches.
3. `rag.construir_consultas()` turns those values into `ConsultaRAG` records and adds a
   transversal query for non-functional requirements. It can also make an integration query
   from the technology names when multiple technologies exist but the model supplied none.
   Query limits are applied in Python, distributing extra searches across technologies.
4. `rag.recuperar_contexto()` executes those queries. It can also repeat the first query for a
   technology with a filter restricting the search to files whose title or filename matches that
   technology.
5. Python selects a balanced set of results across topics, removes duplicate fragment IDs,
   assesses topic coverage, respects the context budget, and formats the final context.

Here, the model creates the initial searches from product requirements and preferences; Python
then bounds and executes them. The system does **not** ask the model to rewrite each query after
seeing the first search results.

## 4. What LangChain does during retrieval

The project keeps retrieval logic in `src/rag.py` rather than using a ready-made
`create_retrieval_chain`:

- The `_Buscador` helper opens the vector store lazily and caches results by collection ID,
  result count, and query text. Repeated searches can therefore avoid another embedding request.
- `_buscar()` first uses LangChain's
  `similarity_search_with_relevance_scores()`. If that operation is unsupported for the
  collection, it logs the fallback and uses `similarity_search()`.
- The default is four nearest results per query. Relevance scores are kept in metadata when
  available.
- For document generation, results are grouped by topic. The first result set for each topic is
  prioritized, then selection proceeds round-robin across topics. Duplicate fragment IDs are
  removed. Selection is capped at 40 fragments by default and further limited by the calculated
  context character budget.
- A technology is considered covered if its name matches a retrieved document's title or
  filename, or if the best available relevance score reaches the configured threshold (0.5 by
  default).

The context budget is calculated from `VLLM_CONTEXTO_MAXIMO`, or the model's published
`max_model_len`, or a 16,384-token fallback. The app subtracts the output reservation
(`VLLM_RESERVA_SALIDA`, 4,096 tokens by default), an estimate for the fixed prompt, and a
256-token safety margin. It converts the remaining budget to characters using a conservative
three-characters-per-token estimate. This budget is why retrieval may pass fewer than 40 chunks
to the document model.

The formatted context starts with the sources available for each topic and then groups actual
fragments by source and section. This gives the document-generation prompt the evidence and its
provenance together.

## 5. Structured output and how Markdown is enforced

The technical `.md` is **not** generated by asking the model to write arbitrary Markdown.
Instead, the model returns a structured `DocumentoTecnico` object, Pydantic validates it, and
Python's `documento_tecnico_a_markdown()` exporter renders the validated object as Markdown.
This division makes the document shape and its export predictable.

The main structured-output path is `_generar_estructurado()` in `src/cadenas.py`:

```python
llm.with_structured_output(schema, method="json_schema")
```

The selected Pydantic class is used as the schema. LangChain asks the configured model endpoint
for schema-conforming output and returns a parsed model object. The project does not manually
split the model's JSON string with a custom JSON parser. It still checks that the returned object
is an instance of the expected schema, and Pydantic validators enforce field-level and
cross-field rules.

For the technical document, `DocumentoTecnico` requires:

- project context and constraints;
- at least one selected technology, each with a name, role, justification, state, and category;
- component organization and integration;
- at least one development rule;
- a list of corpus sources and how each source is used;
- pending decisions and information-insufficient topics.

Validators reject empty required text, duplicate technology names, invalid technology states,
and a document that has neither cited corpus sources nor an explanation of insufficient
information. The prompt requires source paths to match the `[Fuente: ...]` markers in retrieved
context. After generation, Python additionally removes citations not present in the retrieved
source list, adds uncovered topics to `informacion_insuficiente`, and validates the result again.

If structured generation fails validation, `_generar_estructurado()` makes one correction
attempt: it appends a short summary of the validation errors to the original prompt and invokes
the structured model again. If the second attempt also fails, it raises a generation error
instead of exporting an invalid document.

The PRD follows the same broad pattern with its own Pydantic `PRD` schema, then a deterministic
Markdown exporter. Incremental updates to an existing technical document use two more structured
schemas: `PlanCambiosDocumento` describes *which* elements to add, modify, or remove, and
`RedaccionDocumento` contains only the text for planned changes. Python applies and validates
those changes; if that process cannot produce a valid result, the app can fall back to generating
the full document again.

## 6. What “chain” means in LangChain here

A LangChain chain is a runnable pipeline: the output of one step becomes the input to the next.
In this project, the `|` operator is LCEL syntax for composing those steps. For example:

```python
chain = prompt | model | parser
result = chain.invoke(input_values)
```

Conceptually, that means:

```text
input_values -> prompt formats messages -> model responds -> parser converts the response
```

`ChatPromptTemplate` is only the prompt-building step; by itself it does not call the model.
`invoke()` runs the whole pipeline once and returns its final value. `stream()` runs it while
yielding pieces of the result as they become available.

There are two clear LCEL pipelines in this code:

| Purpose | Pipeline | Result |
| --- | --- | --- |
| Detect a requested phase | `DETECTAR_FASE_PROMPT \| llm.with_structured_output(DeteccionFase, method="json_schema")` | A validated `DeteccionFase` object |
| Summarize a phase | `RESUMEN_ETAPA_PROMPT \| llm \| StrOutputParser()` | Plain text |

For phase detection, the input dictionary fills the prompt's variables; the prompt creates
LangChain messages; the structured model returns a `DeteccionFase`. Python then reads
`fase_solicitada` and independently validates the transition. The chain proposes an intent; it
does not mutate the app state.

For summaries, `StrOutputParser` converts the model's response into text chunks suitable for
display. It does not impose a content schema.

Many operations that may look like “chains” are **not** LCEL chains in this application:

- `_generar_estructurado()` formats a prompt, creates a structured-output model, and calls its
  `.invoke()` method. A surrounding Python loop handles schema errors and the one correction
  retry. This is explicit orchestration, not a `prompt | model | parser` expression.
- Chat builds messages with `prompt.format_messages(...)` and calls `model.stream(...)`. Tool
  calls are then inspected and executed by Python, followed by another model stream.
- `rag.recuperar_contexto()` is Python code that runs vector searches, caching, filtering,
  deduplication, coverage checks, and context assembly. It uses LangChain's Chroma integration
  and `Document` objects, but is not a built-in LangChain retrieval chain.

In particular, `llm.bind_tools(...)` tells the model which tool and argument schema it may request.
It does **not** run the tool. Python receives the model's tool-call message, checks it, queries
Chroma, creates the matching `ToolMessage`, and asks the model for its final answer. This is why
the end-to-end control flow is visible in `src/cadenas.py` and `src/app.py`, rather than hidden in
one large chain.

Not every model call returns the same kind of output:

- `with_structured_output(PydanticModel, method="json_schema")` configures structured model output
  and returns a parsed model object, which Pydantic then validates.
- `StrOutputParser()` converts a model response to a string.
- Streaming chat returns message chunks. `_FlujoModelo` combines chunks so tool-call data remains
  available after streaming, while `_emitir_texto()` forwards visible text to Streamlit.
- A separate incremental filter strips `<think>...</think>` reasoning blocks from streamed text.
  It retains a small suffix between chunks so a tag split across chunk boundaries is recognized.
  This is stream cleanup, not Markdown parsing and not RAG chunk overlap.

## 7. The phase state machine: why the model cannot skip steps

The model does not directly change the app's phase. For each user turn, it only proposes a
`fase_solicitada` using the `DeteccionFase` schema. The Python state machine in `src/fases.py`
owns the allowed transitions, and `src/app.py` checks the proposal before doing anything.

```mermaid
stateDiagram-v2
    [*] --> producto
    producto --> tecnica: valid request; generate/update PRD
    tecnica --> finalizado: valid request; generate/update technical document
    tecnica --> producto: return to product definition
    finalizado --> tecnica: reopen technical phase
    finalizado --> producto: reopen product phase; mark technical document stale
    producto --> finalizado: only if a technical document already exists
```

In practical terms:

- **Product phase:** the chat gathers product decisions. Moving to the technical phase ensures
  the PRD exists and is current.
- **Technical phase:** the chat gathers technical preferences. Corpus tool calling is enabled
  here. Moving to the final phase generates or updates the technical document.
- **Finalized phase:** documents are available for download. Returning to an earlier phase marks
  the relevant document as needing an update or as stale.
- **Invalid or unavailable transitions:** Python rejects them with a fixed message. For example,
  the app cannot jump from product to finalized if no technical document has ever been saved.

The app also tracks document flags such as pending PRD changes and an obsolete technical
document. Those flags control whether a document must be regenerated and which download or
update buttons are enabled. The phase detector suggests intent; Python enforces the sequence.

## 8. Source files to follow in the implementation

- [`src/entorno.py`](../src/entorno.py): `.env`, TLS, shared HTTP clients, and logging.
- [`src/indexador.py`](../src/indexador.py): Markdown loading, section grouping, overlap splitting,
  metadata, and Chroma indexing.
- [`src/rag.py`](../src/rag.py): embedding configuration, query construction, similarity search,
  caching, coverage, selection, and source formatting.
- [`src/prompts.py`](../src/prompts.py): phase, chat, extraction, and document prompts.
- [`src/esquemas.py`](../src/esquemas.py): Pydantic output schemas and validators.
- [`src/cadenas.py`](../src/cadenas.py): LangChain clients, structured calls, tool-call handling,
  retries, and update orchestration.
- [`src/fases.py`](../src/fases.py): allowed phase transitions and button state.
- [`src/app.py`](../src/app.py): Streamlit session state and end-to-end orchestration.
- [`src/exportadores.py`](../src/exportadores.py): deterministic Markdown and CSV export.
