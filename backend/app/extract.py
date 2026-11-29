"""Turn sentences into subject-relation-object triples using OpenAI."""
import os
import re

from openai import OpenAI, OpenAIError
from pydantic import BaseModel

BATCH_SIZE = 20

PROMPT = (
    "Extract knowledge graph triples from the numbered sentences. "
    "Each triple is subject -> relation -> object. "
    "Use short, canonical entity names (e.g. 'Marie Curie', not 'she'). "
    "Use a short lowercase verb phrase for the relation (e.g. 'discovered', 'born in'). "
    "Skip sentences that contain no facts."
)


class Triple(BaseModel):
    subject: str
    relation: str
    object: str


class Extraction(BaseModel):
    triples: list[Triple]


def split_sentences(text: str) -> list[str]:
    """Split on line breaks and on . ! ? followed by whitespace."""
    sentences = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                sentences.append(part)
    return sentences


def call_openai(batch: list[str]) -> Extraction:
    """One Responses API call with a strict Structured Outputs schema."""
    numbered = "\n".join(f"{i}. {s}" for i, s in enumerate(batch, 1))
    response = OpenAI().responses.parse(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        instructions=PROMPT,
        input=numbered,
        text_format=Extraction,
    )
    if response.output_parsed is None:
        raise OpenAIError("OpenAI returned no structured output")
    return response.output_parsed


def extract_triples(sentences: list[str]) -> list[Triple]:
    triples = []
    for i in range(0, len(sentences), BATCH_SIZE):
        triples += call_openai(sentences[i : i + BATCH_SIZE]).triples
    return triples
