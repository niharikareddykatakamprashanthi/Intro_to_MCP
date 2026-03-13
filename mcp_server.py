from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts.base import UserMessage
from pydantic import Field

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# Tool to read a doc
@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string."
)
def read_document(
    doc_id:str = Field(description="Id of the document to read")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    
    return docs[doc_id]

# Tool to edit a doc
@mcp.tool(
    name="edit_doc_contents",
    description="Edit the a document by replacing a string in the documents content with a new string."
)
def edit_document(
    doc_id:str = Field(description="Id of the document to edit"),
    old_str:str = Field(description="The text to replace. Must match exaactly including the white space."),
    new_str:str = Field(description="The new text to insert instead of the old text.")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    docs[doc_id] = docs[doc_id].replace(old_str,new_str)

# Resource to return all doc id's
@mcp.resource(
    "docs://documents",
    mime_type = "application/json"

)
def list_docs() -> list[str]:
    return list(docs.keys())

# Resource to return the contents of a particular doc
@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type = "text/plain"
)
def fetch_docs(doc_id:str)->str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]

# Prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in markdown format.",
)
def format_document(
    doc_id: str = Field(description="Rewrites the contents of the document in Markdown format")
) -> list:
    prompt = f"""
You are a writing assistant.

Rewrite the document with the given ID using clean, well-structured Markdown.

The id of the document to be reformatted is:
<document_id>
{doc_id}
</document_id>

Requirements:
- Keep the original meaning.
- Add clear headings (using #, ##, ### where appropriate).
- Use bullet points, numbered lists, and tables when they improve clarity.
- Fix obvious grammar and formatting issues.
- Do NOT describe your changes.
- Do NOT say what you are going to do.
- IMPORTANT: Your entire reply must be ONLY the rewritten document in Markdown. No intro, no explanation.
"""

    return [UserMessage(prompt)]
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
