# UI Testing Flow Generator

## Overview
The UI Testing Flow Generator is a system designed to automatically generate UI testing flows for dynamic web applications, including those with chat-like interfaces that require numeric user inputs. This project leverages FastAPI for managing graph structures and provides services for UI mapping, crawling, graph building, and self-healing.

## Project Structure
```
ui-testing-flow-generator
├── src
│   ├── main.py                # Entry point of the application
│   ├── api                    # API related files
│   │   ├── routes             # API route definitions
│   │   └── models             # Data models for the API
│   ├── services               # Core services for UI testing
│   ├── core                   # Core application logic
│   └── utils                  # Utility functions
├── tests                      # Test cases for the application
├── requirements.txt           # Project dependencies
├── pyproject.toml             # Project metadata and configuration
└── README.md                  # Project documentation
```

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd ui-testing-flow-generator
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage
To start the FastAPI server, run the following command:
```
python src/main.py
```
The API will be available at `http://localhost:8000`.

## Components
- **API**: Manages the endpoints for graph management and test generation.
- **Services**: Contains the logic for UI mapping, crawling, graph building, and self-healing.
- **Core**: Handles configuration and database interactions.
- **Utils**: Provides helper functions for various tasks.

## Testing
To run the tests, use:
```
pytest tests/
```

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.