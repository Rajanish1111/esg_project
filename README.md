# ESG Data Analysis Dashboard 📊

## Overview

This project is an interactive web application built with Streamlit to visualize and analyze Environmental, Social, and Governance (ESG) data for various companies. The dashboard provides users with an intuitive interface to explore ESG scores, compare company performance, and understand the key metrics driving sustainability ratings.



## Features ✨

* **Interactive Dashboard**: A user-friendly interface to view complex ESG data.
* **Company-Specific Analysis**: Select specific companies to view their detailed ESG score breakdown (Environmental, Social, and Governance pillars).
* **Sector Comparison**: Compare ESG performance of companies within the same industry or sector.
* **Data Visualization**: Includes various plots and charts to represent trends and comparisons effectively.

## Tech Stack 💻

* **Language**: Python
* **Web Framework**: Streamlit
* **Data Manipulation**: Pandas
* **Data Visualization**: Plotly / Matplotlib (or your library of choice)

## Setup and Installation

To run this project locally, please follow the steps below:

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd esg_project
    ```

2.  **Create and activate a virtual environment (recommended):**
    ```bash
    # For Windows
    python -m venv venv
    venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required dependencies:**
    *(First, make sure you have a `requirements.txt` file. If not, you can create one by running `pip freeze > requirements.txt` in your terminal.)*
    ```bash
    pip install -r requirements.txt
    ```

## How to Run the Application 🚀

Once the setup is complete, you can launch the Streamlit application with the following command:

```bash
streamlit run app.py
