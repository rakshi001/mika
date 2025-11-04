groq-cli/
├── pyproject.toml
├── setup.py
├── README.md
├── .env.example
├── requirements.txt
├── groq_cli/
│   ├── __init__.py
│   ├── main.py
│   ├── cli.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   └── context.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── file_operations.py
│   │   ├── code_execution.py
│   │   └── search.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   ├── spinner.py
│   │   └── formatter.py
│   └── config/
│       ├── __init__.py
│       └── settings.py
└── tests/
    ├── __init__.py
    └── test_agent.py