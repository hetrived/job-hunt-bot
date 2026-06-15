"""
PRIORITY SCRAPER — hits company career pages directly.
These are checked FIRST before any job portal/aggregator.
Covers 80+ top AI/ML/data startups with USA operations.
"""
import requests
from bs4 import BeautifulSoup
import time
import json

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "analytics engineer", "data engineer", "applied scientist",
    "nlp", "llm", "mlops", "research scientist", "research engineer",
    "junior", "associate", "entry level", "entry-level",
]

# Format: (company_name, careers_url, parser_type)
# parser_type: "greenhouse" | "lever" | "workday" | "html" | "ashby" | "rippling"
COMPANIES = [
    # ── AI / LLM Startups ──────────────────────────────────────
    ("OpenAI",         "https://boards-api.greenhouse.io/v1/boards/openai/jobs?content=true",        "greenhouse"),
    ("Anthropic",      "https://boards-api.greenhouse.io/v1/boards/anthropic/jobs?content=true",     "greenhouse"),
    ("Cohere",         "https://boards-api.greenhouse.io/v1/boards/cohere/jobs?content=true",        "greenhouse"),
    ("Mistral AI",     "https://api.lever.co/v0/postings/mistral?mode=json",                         "lever"),
    ("Together AI",    "https://api.lever.co/v0/postings/together?mode=json",                        "lever"),
    ("Anyscale",       "https://api.lever.co/v0/postings/anyscale?mode=json",                        "lever"),
    ("Modal Labs",     "https://api.lever.co/v0/postings/modal?mode=json",                           "lever"),
    ("Replicate",      "https://boards-api.greenhouse.io/v1/boards/replicate/jobs?content=true",     "greenhouse"),
    ("Perplexity",     "https://boards-api.greenhouse.io/v1/boards/perplexity/jobs?content=true",    "greenhouse"),
    ("Character AI",   "https://boards-api.greenhouse.io/v1/boards/character/jobs?content=true",     "greenhouse"),
    ("Inflection AI",  "https://boards-api.greenhouse.io/v1/boards/inflection/jobs?content=true",    "greenhouse"),
    ("xAI",            "https://boards-api.greenhouse.io/v1/boards/xai/jobs?content=true",           "greenhouse"),
    ("Runway",         "https://api.lever.co/v0/postings/runwayml?mode=json",                        "lever"),
    ("ElevenLabs",     "https://api.lever.co/v0/postings/elevenlabs?mode=json",                      "lever"),
    ("Scale AI",       "https://boards-api.greenhouse.io/v1/boards/scale/jobs?content=true",         "greenhouse"),
    ("Weights & Biases","https://boards-api.greenhouse.io/v1/boards/weights-biases/jobs?content=true","greenhouse"),
    ("Hugging Face",   "https://boards-api.greenhouse.io/v1/boards/huggingface/jobs?content=true",   "greenhouse"),
    ("LangChain",      "https://boards-api.greenhouse.io/v1/boards/langchain/jobs?content=true",     "greenhouse"),
    ("Pinecone",       "https://boards-api.greenhouse.io/v1/boards/pinecone/jobs?content=true",      "greenhouse"),
    ("Weaviate",       "https://boards-api.greenhouse.io/v1/boards/weaviate/jobs?content=true",      "greenhouse"),
    ("Qdrant",         "https://boards-api.greenhouse.io/v1/boards/qdrant/jobs?content=true",        "greenhouse"),
    ("Chroma",         "https://boards-api.greenhouse.io/v1/boards/chroma/jobs?content=true",        "greenhouse"),

    # ── MLOps / Data Infra ─────────────────────────────────────
    ("Databricks",     "https://boards-api.greenhouse.io/v1/boards/databricks/jobs?content=true",    "greenhouse"),
    ("Astronomer",     "https://boards-api.greenhouse.io/v1/boards/astronomer/jobs?content=true",    "greenhouse"),
    ("Prefect",        "https://boards-api.greenhouse.io/v1/boards/prefect/jobs?content=true",       "greenhouse"),
    ("Dagster",        "https://boards-api.greenhouse.io/v1/boards/dagster-labs/jobs?content=true",  "greenhouse"),
    ("Arize AI",       "https://api.lever.co/v0/postings/arize?mode=json",                           "lever"),
    ("WhyLabs",        "https://api.lever.co/v0/postings/whylabs?mode=json",                         "lever"),
    ("Neptune AI",     "https://api.lever.co/v0/postings/neptune-ai?mode=json",                      "lever"),
    ("Tecton",         "https://api.lever.co/v0/postings/tecton?mode=json",                          "lever"),
    ("Fennel AI",      "https://api.lever.co/v0/postings/fennel-ai?mode=json",                       "lever"),
    ("Labelbox",       "https://boards-api.greenhouse.io/v1/boards/labelbox/jobs?content=true",      "greenhouse"),
    ("Snorkel AI",     "https://boards-api.greenhouse.io/v1/boards/snorkel-ai/jobs?content=true",    "greenhouse"),
    ("Clarifai",       "https://boards-api.greenhouse.io/v1/boards/clarifai/jobs?content=true",      "greenhouse"),
    ("Truera",         "https://api.lever.co/v0/postings/truera?mode=json",                          "lever"),

    # ── Data Stack ─────────────────────────────────────────────
    ("dbt Labs",       "https://boards-api.greenhouse.io/v1/boards/dbt-labs/jobs?content=true",      "greenhouse"),
    ("Fivetran",       "https://boards-api.greenhouse.io/v1/boards/fivetran/jobs?content=true",      "greenhouse"),
    ("Airbyte",        "https://boards-api.greenhouse.io/v1/boards/airbyte/jobs?content=true",       "greenhouse"),
    ("Hightouch",      "https://boards-api.greenhouse.io/v1/boards/hightouch/jobs?content=true",     "greenhouse"),
    ("Census",         "https://boards-api.greenhouse.io/v1/boards/census/jobs?content=true",        "greenhouse"),
    ("Monte Carlo",    "https://boards-api.greenhouse.io/v1/boards/monte-carlo-data/jobs?content=true","greenhouse"),
    ("Datafold",       "https://boards-api.greenhouse.io/v1/boards/datafold/jobs?content=true",      "greenhouse"),
    ("Hex",            "https://boards-api.greenhouse.io/v1/boards/hex/jobs?content=true",           "greenhouse"),
    ("Metabase",       "https://boards-api.greenhouse.io/v1/boards/metabase/jobs?content=true",      "greenhouse"),

    # ── Fintech Startups ────────────────────────────────────────
    ("Brex",           "https://boards-api.greenhouse.io/v1/boards/brex/jobs?content=true",          "greenhouse"),
    ("Ramp",           "https://boards-api.greenhouse.io/v1/boards/ramp/jobs?content=true",          "greenhouse"),
    ("Rippling",       "https://boards-api.greenhouse.io/v1/boards/rippling/jobs?content=true",      "greenhouse"),
    ("Plaid",          "https://boards-api.greenhouse.io/v1/boards/plaid/jobs?content=true",         "greenhouse"),
    ("Stripe",         "https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true",        "greenhouse"),
    ("Mercury",        "https://boards-api.greenhouse.io/v1/boards/mercury/jobs?content=true",       "greenhouse"),
    ("Modern Treasury","https://boards-api.greenhouse.io/v1/boards/modern-treasury/jobs?content=true","greenhouse"),

    # ── Health / Bio ────────────────────────────────────────────
    ("Instabase",      "https://boards-api.greenhouse.io/v1/boards/instabase/jobs?content=true",     "greenhouse"),
    ("Superblocks",    "https://boards-api.greenhouse.io/v1/boards/superblocks/jobs?content=true",   "greenhouse"),
    ("Retool",         "https://boards-api.greenhouse.io/v1/boards/retool/jobs?content=true",        "greenhouse"),

    # ── Extra AI startups ───────────────────────────────────────
    ("Vanta",          "https://boards-api.greenhouse.io/v1/boards/vanta/jobs?content=true",         "greenhouse"),
    ("Notion",         "https://boards-api.greenhouse.io/v1/boards/notion/jobs?content=true",        "greenhouse"),
    ("Linear",         "https://boards-api.greenhouse.io/v1/boards/linear/jobs?content=true",        "greenhouse"),
    ("Vercel",         "https://boards-api.greenhouse.io/v1/boards/vercel/jobs?content=true",        "greenhouse"),
    ("Supabase",       "https://boards-api.greenhouse.io/v1/boards/supabase/jobs?content=true",      "greenhouse"),
    ("Neon",           "https://api.lever.co/v0/postings/neon?mode=json",                            "lever"),
    ("Turso",          "https://api.lever.co/v0/postings/turso?mode=json",                           "lever"),
    ("Luma AI",        "https://api.lever.co/v0/postings/luma-ai?mode=json",                         "lever"),
    ("Midjourney",     "https://boards-api.greenhouse.io/v1/boards/midjourney/jobs?content=true",    "greenhouse"),
    ("Harvey AI",      "https://boards-api.greenhouse.io/v1/boards/harvey/jobs?content=true",        "greenhouse"),
    ("Adept AI",       "https://boards-api.greenhouse.io/v1/boards/adept/jobs?content=true",         "greenhouse"),
    ("Cognition AI",   "https://boards-api.greenhouse.io/v1/boards/cognition/jobs?content=true",     "greenhouse"),
    ("Sierra AI",      "https://boards-api.greenhouse.io/v1/boards/sierra/jobs?content=true",        "greenhouse"),
    ("Writer",         "https://boards-api.greenhouse.io/v1/boards/writer/jobs?content=true",        "greenhouse"),
    ("Imbue",          "https://boards-api.greenhouse.io/v1/boards/imbue/jobs?content=true",         "greenhouse"),
    ("Descript",       "https://boards-api.greenhouse.io/v1/boards/descript/jobs?content=true",      "greenhouse"),
    ("Hex",            "https://api.lever.co/v0/postings/hex?mode=json",                             "lever"),
    ("Weights Biases", "https://api.lever.co/v0/postings/weights-biases?mode=json",                  "lever"),
    ("Cohere",         "https://api.lever.co/v0/postings/cohere?mode=json",                          "lever"),
    ("Scale AI",       "https://api.lever.co/v0/postings/scale-ai?mode=json",                        "lever"),

    # ── More startups across all USA ──────────────────────────
    ("Airtable",       "https://boards-api.greenhouse.io/v1/boards/airtable/jobs?content=true",      "greenhouse"),
    ("Amplitude",      "https://boards-api.greenhouse.io/v1/boards/amplitude/jobs?content=true",     "greenhouse"),
    ("Benchling",      "https://boards-api.greenhouse.io/v1/boards/benchling/jobs?content=true",     "greenhouse"),
    ("Chime",          "https://boards-api.greenhouse.io/v1/boards/chime/jobs?content=true",         "greenhouse"),
    ("Coinbase",       "https://boards-api.greenhouse.io/v1/boards/coinbase/jobs?content=true",      "greenhouse"),
    ("Deel",           "https://boards-api.greenhouse.io/v1/boards/deel/jobs?content=true",          "greenhouse"),
    ("Figma",          "https://boards-api.greenhouse.io/v1/boards/figma/jobs?content=true",         "greenhouse"),
    ("Flexport",       "https://boards-api.greenhouse.io/v1/boards/flexport/jobs?content=true",      "greenhouse"),
    ("Gong",           "https://boards-api.greenhouse.io/v1/boards/gong/jobs?content=true",          "greenhouse"),
    ("Gusto",          "https://boards-api.greenhouse.io/v1/boards/gusto/jobs?content=true",         "greenhouse"),
    ("Intercom",       "https://boards-api.greenhouse.io/v1/boards/intercom/jobs?content=true",      "greenhouse"),
    ("Lattice",        "https://boards-api.greenhouse.io/v1/boards/lattice/jobs?content=true",       "greenhouse"),
    ("Lyft",           "https://boards-api.greenhouse.io/v1/boards/lyft/jobs?content=true",          "greenhouse"),
    ("Mixpanel",       "https://boards-api.greenhouse.io/v1/boards/mixpanel/jobs?content=true",      "greenhouse"),
    ("Navan",          "https://boards-api.greenhouse.io/v1/boards/navan/jobs?content=true",         "greenhouse"),
    ("Persona",        "https://boards-api.greenhouse.io/v1/boards/persona/jobs?content=true",       "greenhouse"),
    ("Replit",         "https://boards-api.greenhouse.io/v1/boards/replit/jobs?content=true",        "greenhouse"),
    ("Robinhood",      "https://boards-api.greenhouse.io/v1/boards/robinhood/jobs?content=true",     "greenhouse"),
    ("Samsara",        "https://boards-api.greenhouse.io/v1/boards/samsara/jobs?content=true",       "greenhouse"),
    ("Sigma Computing","https://boards-api.greenhouse.io/v1/boards/sigmacomputing/jobs?content=true","greenhouse"),
    ("Thoughtspot",    "https://boards-api.greenhouse.io/v1/boards/thoughtspot/jobs?content=true",   "greenhouse"),
    ("Toast",          "https://boards-api.greenhouse.io/v1/boards/toast/jobs?content=true",         "greenhouse"),
    ("Whatnot",        "https://boards-api.greenhouse.io/v1/boards/whatnot/jobs?content=true",       "greenhouse"),
    ("Wiz",            "https://boards-api.greenhouse.io/v1/boards/wiz/jobs?content=true",           "greenhouse"),
    ("Abnormal Security","https://boards-api.greenhouse.io/v1/boards/abnormalsecurity/jobs?content=true","greenhouse"),
    ("Watershed",      "https://boards-api.greenhouse.io/v1/boards/watershed/jobs?content=true",     "greenhouse"),
    ("Glean",          "https://api.lever.co/v0/postings/glean?mode=json",                           "lever"),
    ("Runway ML",      "https://api.lever.co/v0/postings/runwayml?mode=json",                        "lever"),
    ("Gretel AI",      "https://api.lever.co/v0/postings/gretel-ai?mode=json",                       "lever"),
    ("Tonic AI",       "https://api.lever.co/v0/postings/tonic-ai?mode=json",                        "lever"),
    ("Unstructured",   "https://api.lever.co/v0/postings/unstructured?mode=json",                    "lever"),
    ("Vapi",           "https://api.lever.co/v0/postings/vapi?mode=json",                            "lever"),
    ("Canva",          "https://boards-api.greenhouse.io/v1/boards/canva/jobs?content=true",         "greenhouse"),
    ("Cockroach Labs", "https://boards-api.greenhouse.io/v1/boards/cockroachlabs/jobs?content=true", "greenhouse"),
    ("Asana",          "https://boards-api.greenhouse.io/v1/boards/asana/jobs?content=true",         "greenhouse"),
    ("Workato",        "https://boards-api.greenhouse.io/v1/boards/workato/jobs?content=true",       "greenhouse"),
    ("Sourcegraph",    "https://boards-api.greenhouse.io/v1/boards/sourcegraph/jobs?content=true",   "greenhouse"),
    ("Temporal",       "https://boards-api.greenhouse.io/v1/boards/temporal/jobs?content=true",      "greenhouse"),
    ("Skydio",         "https://boards-api.greenhouse.io/v1/boards/skydio/jobs?content=true",        "greenhouse"),
    ("Noom",           "https://boards-api.greenhouse.io/v1/boards/noom/jobs?content=true",          "greenhouse"),
    ("Postman",        "https://boards-api.greenhouse.io/v1/boards/postman/jobs?content=true",       "greenhouse"),
    ("Checkr",         "https://boards-api.greenhouse.io/v1/boards/checkr/jobs?content=true",        "greenhouse"),
    ("Grafana Labs",   "https://boards-api.greenhouse.io/v1/boards/grafana/jobs?content=true",       "greenhouse"),

    # ── More AI / LLM Startups ─────────────────────────────────
    ("Perplexity AI",  "https://boards-api.greenhouse.io/v1/boards/perplexity/jobs?content=true",    "greenhouse"),
    ("Together AI",    "https://boards-api.greenhouse.io/v1/boards/togetherai/jobs?content=true",    "greenhouse"),
    ("Groq",           "https://boards-api.greenhouse.io/v1/boards/groq/jobs?content=true",          "greenhouse"),
    ("Modal Labs",     "https://boards-api.greenhouse.io/v1/boards/modal/jobs?content=true",         "greenhouse"),
    ("Replicate",      "https://boards-api.greenhouse.io/v1/boards/replicate/jobs?content=true",     "greenhouse"),
    ("Baseten",        "https://boards-api.greenhouse.io/v1/boards/baseten/jobs?content=true",       "greenhouse"),
    ("Deepgram",       "https://boards-api.greenhouse.io/v1/boards/deepgram/jobs?content=true",      "greenhouse"),
    ("AssemblyAI",     "https://boards-api.greenhouse.io/v1/boards/assemblyai/jobs?content=true",    "greenhouse"),
    ("ElevenLabs",     "https://boards-api.greenhouse.io/v1/boards/elevenlabs/jobs?content=true",    "greenhouse"),
    ("Synthesia",      "https://boards-api.greenhouse.io/v1/boards/synthesia/jobs?content=true",     "greenhouse"),
    ("Runway",         "https://boards-api.greenhouse.io/v1/boards/runway/jobs?content=true",        "greenhouse"),
    ("Covariant",      "https://boards-api.greenhouse.io/v1/boards/covariant/jobs?content=true",     "greenhouse"),
    ("Figure AI",      "https://boards-api.greenhouse.io/v1/boards/figure/jobs?content=true",        "greenhouse"),
    ("Vellum AI",      "https://api.lever.co/v0/postings/vellum?mode=json",                          "lever"),
    ("LangChain",      "https://api.lever.co/v0/postings/langchain?mode=json",                       "lever"),
    ("Physical Intelligence", "https://api.lever.co/v0/postings/physical-intelligence?mode=json",    "lever"),

    # ── More Data / Analytics Startups ─────────────────────────
    ("Preset",         "https://boards-api.greenhouse.io/v1/boards/preset/jobs?content=true",        "greenhouse"),
    ("StarTree",       "https://boards-api.greenhouse.io/v1/boards/startree/jobs?content=true",      "greenhouse"),
    ("Imply",          "https://boards-api.greenhouse.io/v1/boards/imply/jobs?content=true",         "greenhouse"),
    ("MotherDuck",     "https://boards-api.greenhouse.io/v1/boards/motherduck/jobs?content=true",    "greenhouse"),
    ("Atlan",          "https://boards-api.greenhouse.io/v1/boards/atlan/jobs?content=true",         "greenhouse"),
    ("Alation",        "https://boards-api.greenhouse.io/v1/boards/alation/jobs?content=true",       "greenhouse"),
    ("Rill Data",      "https://boards-api.greenhouse.io/v1/boards/rill/jobs?content=true",          "greenhouse"),
    ("Lightdash",      "https://api.lever.co/v0/postings/lightdash?mode=json",                       "lever"),
    ("Sifflet",        "https://api.lever.co/v0/postings/sifflet?mode=json",                         "lever"),
    ("Secoda",         "https://api.lever.co/v0/postings/secoda?mode=json",                          "lever"),

    # ── Enterprise AI & Automation ──────────────────────────────
    ("Moveworks",      "https://boards-api.greenhouse.io/v1/boards/moveworks/jobs?content=true",     "greenhouse"),
    ("Observe AI",     "https://boards-api.greenhouse.io/v1/boards/observe-ai/jobs?content=true",    "greenhouse"),
    ("Cresta",         "https://boards-api.greenhouse.io/v1/boards/cresta/jobs?content=true",        "greenhouse"),
    ("Forethought",    "https://boards-api.greenhouse.io/v1/boards/forethought/jobs?content=true",   "greenhouse"),
    ("Aisera",         "https://boards-api.greenhouse.io/v1/boards/aisera/jobs?content=true",        "greenhouse"),
    ("Freshworks",     "https://boards-api.greenhouse.io/v1/boards/freshworks/jobs?content=true",    "greenhouse"),

    # ── Cybersecurity Startups ──────────────────────────────────
    ("Lacework",       "https://boards-api.greenhouse.io/v1/boards/lacework/jobs?content=true",      "greenhouse"),
    ("Orca Security",  "https://boards-api.greenhouse.io/v1/boards/orca/jobs?content=true",          "greenhouse"),
    ("Snyk",           "https://boards-api.greenhouse.io/v1/boards/snyk/jobs?content=true",          "greenhouse"),
    ("Axonius",        "https://boards-api.greenhouse.io/v1/boards/axonius/jobs?content=true",       "greenhouse"),
    ("Lacework",       "https://boards-api.greenhouse.io/v1/boards/lacework/jobs?content=true",      "greenhouse"),
    ("Cybereason",     "https://boards-api.greenhouse.io/v1/boards/cybereason/jobs?content=true",    "greenhouse"),

    # ── HealthTech ──────────────────────────────────────────────
    ("Tempus",         "https://boards-api.greenhouse.io/v1/boards/tempus/jobs?content=true",        "greenhouse"),
    ("Flatiron Health","https://boards-api.greenhouse.io/v1/boards/flatiron/jobs?content=true",      "greenhouse"),
    ("Komodo Health",  "https://boards-api.greenhouse.io/v1/boards/komodo-health/jobs?content=true", "greenhouse"),
    ("Oscar Health",   "https://boards-api.greenhouse.io/v1/boards/oscar/jobs?content=true",         "greenhouse"),
    ("Spring Health",  "https://boards-api.greenhouse.io/v1/boards/spring-health/jobs?content=true", "greenhouse"),
    ("Headspace",      "https://boards-api.greenhouse.io/v1/boards/headspace/jobs?content=true",     "greenhouse"),

    # ── Fintech / Insurtech ─────────────────────────────────────
    ("Marqeta",        "https://boards-api.greenhouse.io/v1/boards/marqeta/jobs?content=true",       "greenhouse"),
    ("Socure",         "https://boards-api.greenhouse.io/v1/boards/socure/jobs?content=true",        "greenhouse"),
    ("Sift",           "https://boards-api.greenhouse.io/v1/boards/sift/jobs?content=true",          "greenhouse"),
    ("Blend",          "https://boards-api.greenhouse.io/v1/boards/blend/jobs?content=true",         "greenhouse"),
    ("Carta",          "https://boards-api.greenhouse.io/v1/boards/carta/jobs?content=true",         "greenhouse"),
    ("Addepar",        "https://boards-api.greenhouse.io/v1/boards/addepar/jobs?content=true",       "greenhouse"),
    ("Upstart",        "https://boards-api.greenhouse.io/v1/boards/upstart/jobs?content=true",       "greenhouse"),
    ("Sardine",        "https://api.lever.co/v0/postings/sardine?mode=json",                         "lever"),

    # ── Developer Tools / Cloud Infra ───────────────────────────
    ("PlanetScale",    "https://boards-api.greenhouse.io/v1/boards/planetscale/jobs?content=true",   "greenhouse"),
    ("Render",         "https://boards-api.greenhouse.io/v1/boards/render/jobs?content=true",        "greenhouse"),
    ("Harness",        "https://boards-api.greenhouse.io/v1/boards/harness/jobs?content=true",       "greenhouse"),
    ("BuildKite",      "https://boards-api.greenhouse.io/v1/boards/buildkite/jobs?content=true",     "greenhouse"),
    ("CircleCI",       "https://boards-api.greenhouse.io/v1/boards/circleci/jobs?content=true",      "greenhouse"),
    ("Railway",        "https://api.lever.co/v0/postings/railway?mode=json",                         "lever"),
    ("Dagger",         "https://api.lever.co/v0/postings/dagger?mode=json",                          "lever"),

    # ── Marketing / E-commerce ──────────────────────────────────
    ("Faire",          "https://boards-api.greenhouse.io/v1/boards/faire/jobs?content=true",         "greenhouse"),
    ("Attentive",      "https://boards-api.greenhouse.io/v1/boards/attentive/jobs?content=true",     "greenhouse"),
    ("Klaviyo",        "https://boards-api.greenhouse.io/v1/boards/klaviyo/jobs?content=true",       "greenhouse"),
    ("Yotpo",          "https://boards-api.greenhouse.io/v1/boards/yotpo/jobs?content=true",         "greenhouse"),

    # ── HR Tech / EdTech ────────────────────────────────────────
    ("Betterworks",    "https://boards-api.greenhouse.io/v1/boards/betterworks/jobs?content=true",   "greenhouse"),
    ("Coursera",       "https://boards-api.greenhouse.io/v1/boards/coursera/jobs?content=true",      "greenhouse"),
    ("Duolingo",       "https://boards-api.greenhouse.io/v1/boards/duolingo/jobs?content=true",      "greenhouse"),
    ("Leapsome",       "https://api.lever.co/v0/postings/leapsome?mode=json",                        "lever"),

    # ── Ashby HQ companies (slug = org name on ashby) ──────────
    ("Linear",         "linear",                                                                      "ashby"),
    ("Vercel",         "vercel",                                                                      "ashby"),
    ("Luma AI",        "lumaai",                                                                      "ashby"),
    ("Cursor",         "anysphere",                                                                   "ashby"),
    ("Glean",          "glean",                                                                       "ashby"),
    ("Vanta",          "vanta",                                                                       "ashby"),
    ("Retool",         "retool",                                                                      "ashby"),
    ("Hex",            "hex",                                                                         "ashby"),
    ("Notion",         "notion",                                                                      "ashby"),
    ("Replit",         "replit",                                                                      "ashby"),
    ("Supabase",       "supabase",                                                                    "ashby"),
    ("Temporal",       "temporal",                                                                    "ashby"),
    ("Descript",       "descript",                                                                    "ashby"),
    ("Harvey",         "harvey",                                                                      "ashby"),
    ("Cohere",         "cohere",                                                                      "ashby"),
    ("Cognition AI",   "cognition",                                                                   "ashby"),
    ("Sierra AI",      "sierra",                                                                      "ashby"),
    ("Writer",         "writer",                                                                      "ashby"),
    ("Baseten",        "baseten",                                                                     "ashby"),
    ("Modal",          "modal",                                                                       "ashby"),
    ("Groq",           "groq",                                                                        "ashby"),
    ("Vapi",           "vapi",                                                                        "ashby"),
    ("Deepgram",       "deepgram",                                                                    "ashby"),
    ("AssemblyAI",     "assemblyai",                                                                  "ashby"),
    ("Sardine",        "sardine",                                                                     "ashby"),
    ("Watershed",      "watershed",                                                                   "ashby"),
    ("Hightouch",      "hightouch",                                                                   "ashby"),
    ("Preset",         "preset",                                                                      "ashby"),
    ("Secoda",         "secoda",                                                                      "ashby"),
    ("Atlan",          "atlan",                                                                       "ashby"),
    ("Komodo Health",  "komodohealth",                                                                "ashby"),
    ("Spring Health",  "springhealth",                                                                "ashby"),
    ("Headspace",      "headspace",                                                                   "ashby"),
    ("Marqeta",        "marqeta",                                                                     "ashby"),
    ("Socure",         "socure",                                                                      "ashby"),
    ("Upstart",        "upstart",                                                                     "ashby"),
    ("Render",         "render",                                                                      "ashby"),
    ("Harness",        "harness",                                                                     "ashby"),
    ("Attentive",      "attentive",                                                                   "ashby"),
    ("Klaviyo",        "klaviyo",                                                                     "ashby"),
    ("Faire",          "faire",                                                                       "ashby"),

    # ── Workday companies ───────────────────────────────────────
    ("Rippling",       "https://rippling.wd1.myworkdayjobs.com/wday/cxs/rippling/Rippling/jobs",     "workday"),
    ("Gong",           "https://gong.wd1.myworkdayjobs.com/wday/cxs/gong/Gong_External/jobs",        "workday"),
    ("Samsara",        "https://samsara.wd5.myworkdayjobs.com/wday/cxs/samsara/Samsara/jobs",        "workday"),
    ("Toast",          "https://toast.wd5.myworkdayjobs.com/wday/cxs/toast/ToastCareers/jobs",       "workday"),
    ("Brex",           "https://brex.wd1.myworkdayjobs.com/wday/cxs/brex/Brex/jobs",                "workday"),
    ("Plaid",          "https://plaid.wd1.myworkdayjobs.com/wday/cxs/plaid/Plaid/jobs",              "workday"),
    ("Figma",          "https://figma.wd5.myworkdayjobs.com/wday/cxs/figma/Figma/jobs",              "workday"),
    ("Asana",          "https://asana.wd5.myworkdayjobs.com/wday/cxs/asana/AsanaJobs/jobs",          "workday"),
    ("Amplitude",      "https://amplitude.wd1.myworkdayjobs.com/wday/cxs/amplitude/Amplitude/jobs",  "workday"),
    ("Mixpanel",       "https://mixpanel.wd1.myworkdayjobs.com/wday/cxs/mixpanel/Mixpanel/jobs",     "workday"),
    ("Benchling",      "https://benchling.wd1.myworkdayjobs.com/wday/cxs/benchling/Benchling/jobs",  "workday"),
    ("Intercom",       "https://intercom.wd1.myworkdayjobs.com/wday/cxs/intercom/Intercom/jobs",     "workday"),
    ("Gusto",          "https://gusto.wd1.myworkdayjobs.com/wday/cxs/gusto/Gusto/jobs",              "workday"),
    ("Lattice",        "https://lattice.wd1.myworkdayjobs.com/wday/cxs/lattice/Lattice/jobs",        "workday"),
    ("Navan",          "https://navan.wd1.myworkdayjobs.com/wday/cxs/navan/Navan/jobs",              "workday"),
    ("Persona",        "https://persona.wd1.myworkdayjobs.com/wday/cxs/persona/Persona/jobs",        "workday"),
    ("Checkr",         "https://checkr.wd1.myworkdayjobs.com/wday/cxs/checkr/Checkr/jobs",           "workday"),
    ("Postman",        "https://postman.wd1.myworkdayjobs.com/wday/cxs/postman/Postman/jobs",        "workday"),
    ("Whatnot",        "https://whatnot.wd1.myworkdayjobs.com/wday/cxs/whatnot/Whatnot/jobs",        "workday"),
    ("Wiz",            "https://wiz.wd1.myworkdayjobs.com/wday/cxs/wiz/Wiz/jobs",                   "workday"),
    ("CrowdStrike",    "https://crowdstrike.wd5.myworkdayjobs.com/wday/cxs/crowdstrike/crowdstrikecareers/jobs", "workday"),
    ("SentinelOne",    "https://sentinelone.wd1.myworkdayjobs.com/wday/cxs/sentinelone/SentinelOne/jobs", "workday"),
    ("UiPath",         "https://uipath.wd3.myworkdayjobs.com/wday/cxs/uipath/UiPath/jobs",           "workday"),
    ("Tempus",         "https://tempus.wd1.myworkdayjobs.com/wday/cxs/tempus/Tempus/jobs",           "workday"),
    ("Flatiron Health","https://flatiron.wd1.myworkdayjobs.com/wday/cxs/flatiron/Flatiron/jobs",     "workday"),
    ("Carta",          "https://carta.wd1.myworkdayjobs.com/wday/cxs/carta/Carta/jobs",              "workday"),
    ("Addepar",        "https://addepar.wd1.myworkdayjobs.com/wday/cxs/addepar/Addepar/jobs",        "workday"),
    ("Coursera",       "https://coursera.wd5.myworkdayjobs.com/wday/cxs/coursera/Coursera/jobs",     "workday"),
    ("Duolingo",       "https://duolingo.wd1.myworkdayjobs.com/wday/cxs/duolingo/Duolingo/jobs",     "workday"),
    ("Freshworks",     "https://freshworks.wd1.myworkdayjobs.com/wday/cxs/freshworks/Freshworks/jobs","workday"),
    ("Snyk",           "https://snyk.wd1.myworkdayjobs.com/wday/cxs/snyk/Snyk/jobs",                "workday"),
]


def _matches_role(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def _is_usa(location: str) -> bool:
    if not location:
        return True   # assume remote/flexible
    loc = location.lower()
    USA = ["us", "usa", "united states", "remote", "new york", "san francisco",
           "chicago", "austin", "seattle", "boston", "los angeles", "denver",
           "miami", "atlanta", "ny,", "ca,", "tx,", "wa,", "ma,", "il,",
           "co,", "fl,", "ga,", ", ny", ", ca", ", tx", "anywhere"]
    return any(u in loc for u in USA)


def _strip_html(html: str) -> str:
    if not html:
        return ""
    return BeautifulSoup(html, "html.parser").get_text(" ", strip=True)


def _scrape_greenhouse(company_name: str, url: str) -> list[dict]:
    jobs = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return jobs
        for job in r.json().get("jobs", []):
            title = job.get("title", "")
            if not _matches_role(title):
                continue
            loc_raw  = job.get("location", {})
            location = loc_raw.get("name", "") if isinstance(loc_raw, dict) else str(loc_raw)
            if not _is_usa(location):
                continue
            desc = _strip_html(job.get("content", ""))
            # Greenhouse uses updated_at as the posting date
            from datetime import datetime, timezone
            raw_date = job.get("updated_at") or job.get("first_published") or ""
            posted_at = None
            if raw_date:
                try:
                    posted_at = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                except Exception:
                    pass
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    location or "USA (Remote)",
                "url":         job.get("absolute_url", ""),
                "source":      "company_careers",
                "description": (title + " " + desc)[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Careers] Greenhouse {company_name}: {e}")
    return jobs


def _scrape_lever(company_name: str, url: str) -> list[dict]:
    jobs = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return jobs
        for job in r.json():
            title = job.get("text", "")
            if not _matches_role(title):
                continue
            location = job.get("categories", {}).get("location", "")
            if not _is_usa(location):
                continue
            desc = job.get("descriptionPlain", "") or _strip_html(job.get("description", ""))
            from datetime import datetime, timezone
            raw_ts = job.get("createdAt")  # Lever uses Unix ms timestamp
            posted_at = None
            if raw_ts:
                try:
                    posted_at = datetime.fromtimestamp(int(raw_ts) / 1000, tz=timezone.utc)
                except Exception:
                    pass
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    location or "USA",
                "url":         job.get("hostedUrl", ""),
                "source":      "company_careers",
                "description": (title + " " + desc)[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Careers] Lever {company_name}: {e}")
    return jobs


def _scrape_ashby(company_name: str, url: str) -> list[dict]:
    """Ashby HQ public API — used by many modern startups."""
    jobs = []
    try:
        # url is the ashby org slug e.g. "linear" → POST to their GraphQL-like endpoint
        r = requests.post(
            "https://api.ashbyhq.com/posting-api/job-board",
            json={"organizationHostedJobsPageName": url},
            headers={**HEADERS, "Content-Type": "application/json"},
            timeout=12,
        )
        if r.status_code != 200:
            return jobs
        for job in r.json().get("jobs", []):
            title = job.get("title", "")
            if not _matches_role(title):
                continue
            location = job.get("location", "")
            if not _is_usa(location):
                continue
            desc = _strip_html(job.get("descriptionHtml", "")) or job.get("descriptionPlain", "")
            from datetime import datetime, timezone
            raw_date = job.get("publishedDate") or job.get("updatedAt") or ""
            posted_at = None
            if raw_date:
                try:
                    posted_at = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                except Exception:
                    pass
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    location or "USA",
                "url":         job.get("jobUrl", ""),
                "source":      "company_careers",
                "description": (title + " " + desc)[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Careers] Ashby {company_name}: {e}")
    return jobs


def _scrape_workday(company_name: str, url: str) -> list[dict]:
    """Workday jobs API — url is the full search endpoint with limit param."""
    jobs = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            return jobs
        data = r.json()
        postings = data.get("jobPostings", [])
        for job in postings:
            title = job.get("title", "")
            if not _matches_role(title):
                continue
            location = job.get("locationsText", "") or job.get("primaryLocation", "")
            if not _is_usa(location):
                continue
            # Workday has a separate detail page; use the external URL directly
            ext_path = job.get("externalPath", "")
            base = url.split("/wday/")[0] if "/wday/" in url else url.split("/api/")[0]
            job_url = base + ext_path if ext_path.startswith("/") else ext_path
            from datetime import datetime, timezone
            raw_date = job.get("postedOn", "")
            posted_at = None
            if raw_date:
                try:
                    posted_at = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                except Exception:
                    pass
            desc = job.get("jobDescription", {}).get("jobDescription", "") if isinstance(job.get("jobDescription"), dict) else ""
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    location or "USA",
                "url":         job_url,
                "source":      "company_careers",
                "description": (title + " " + _strip_html(desc))[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Careers] Workday {company_name}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    print(f"[Careers] Checking {len(COMPANIES)} company career pages directly...")
    for company_name, url, parser in COMPANIES:
        if parser == "greenhouse":
            jobs = _scrape_greenhouse(company_name, url)
        elif parser == "lever":
            jobs = _scrape_lever(company_name, url)
        elif parser == "ashby":
            jobs = _scrape_ashby(company_name, url)
        elif parser == "workday":
            jobs = _scrape_workday(company_name, url)
        else:
            jobs = []
        for j in jobs:
            key = j.get("url") or (j["title"] + j["company"])
            if key and key not in seen:
                seen.add(key)
                all_jobs.append(j)
        time.sleep(0.4)
    print(f"[Careers] Found {len(all_jobs)} jobs from company career pages.")
    return all_jobs
