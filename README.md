# Weather Agent: a sequential agent with LangGraph

Ask about the weather in plain English and get current conditions, a forecast and a written analysis.

## How it works

```
question → llm_query_classifier → extract_weather → llm_summary → answer
           (LLM finds the city)   (Visual Crossing)  (LLM explains)
```

- **LangGraph** runs the three steps in a fixed order
- **Groq** (`openai/gpt-oss-20b`) is the language model
- **Visual Crossing** supplies the weather data
- **Streamlit** provides the web interface

## Setup

You need Python and a Groq API key. The project was tested with Python 3.14.

```bash
python -m venv env
source env/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_key_here
```

## Run

Web app, at http://localhost:8501:

```bash
cd src
streamlit run app.py
```

Command line:

```bash
cd src
python complier.py
```

## Run with Docker

```bash
docker build -t weather-agent .
docker run --env-file .env -p 127.0.0.1:8501:8501 weather-agent
```

Then open http://localhost:8501. In `.env`, write values without quotes.

## Project structure

```
├── main.ipynb            # notebook prototype
├── requirements.txt
├── dockerfile            # container image
└── src/
    ├── state.py          # shared graph state
    ├── LLM.py            # model setup
    ├── nodes_edge.py     # graph definition
    ├── complier.py       # command-line entry point
    ├── app.py            # Streamlit app
    ├── assets/           # background image
    ├── .streamlit/       # theme
    └── functions/        # one file per graph step
```

## Known limitations

- Temperatures are in °F and wind speed in mph.
- Weather requests are sent without an API key, which may stop working.
- Errors from the weather API, such as an unknown city, are not handled clearly.
