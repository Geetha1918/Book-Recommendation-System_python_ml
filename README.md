📚 Folio – Book Recommendation System

Overview
Folio is a Machine Learning-based Book Recommendation System designed to help users discover books that match their interests and reading preferences. The system analyzes book attributes such as ratings, language, author information, and other features to generate personalized recommendations.
The project includes data preprocessing, exploratory data analysis (EDA), feature engineering, and a recommendation engine built using K-Nearest Neighbors (KNN). An interactive web interface was developed using Streamlit to provide a user-friendly experience. :contentReference[oaicite:0]{index=0}

Features

- Personalized book recommendations
- Genre-based book discovery
- AI-powered recommendation suggestions
- Interactive Streamlit web application
- Data visualization and exploratory analysis
- Filtering based on ratings and genres
- Random book discovery option
- Top-rated books recommendation

---

Dataset

The dataset contains:

- 11,123 books
- 12 features
- Book title
- Authors
- Average rating
- Language code
- Number of pages
- Ratings count
- Text reviews count
- Publisher information

The data was cleaned, validated, and preprocessed before model training. :contentReference[oaicite:1]{index=1}

---

Technologies Used

Programming Language
- Python

Libraries
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Streamlit

Machine Learning
- K-Nearest Neighbors (KNN)

Data Preprocessing

The following preprocessing techniques were applied:

- Missing value handling
- Duplicate record removal
- Feature engineering
- One-Hot Encoding
- Min-Max Scaling
- Similarity matrix generation

These steps improved recommendation quality and model performance. :contentReference[oaicite:2]{index=2}

Exploratory Data Analysis (EDA)

The project includes:

- Correlation Heatmaps
- Rating Distribution Analysis
- Top Authors Analysis
- Most Occurring Books
- Language-wise Rating Analysis
- Ratings vs Reviews Analysis

EDA helped identify important patterns influencing recommendation quality. :contentReference[oaicite:3]{index=3}

Recommendation Methods

Genre Match
Recommends books from similar genres.

Random Discovery
Suggests random books for exploration.

AI-Powered Recommendation
Uses machine learning techniques to identify similar books based on features.

Top Rated
Displays highly rated books from the dataset.

---

Project Structure

Book-Recommendation-System/
│
├── app.py
├── books.csv
├── README.md
├── requirements.txt
├── screenshots/
│
└── notebooks/
    └── Book Recommendation System.ipynb





## How to Run

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Application

```bash
streamlit run app.py
```

### Open Browser

```
http://localhost:8501
```

---

## Future Enhancements

- User login and authentication
- Collaborative filtering
- Deep learning recommendations
- Goodreads/Amazon integration
- Mobile application support
- Real-time recommendation updates

---

## Author

**Geetha Sri Gorrela**

B.Tech – Computer Science and Engineering  
Lovely Professional University

---

## Project Outcome

This project demonstrates the practical application of Machine Learning, Data Analysis, Feature Engineering, and Recommendation Systems in solving real-world personalization problems. It improves the book discovery process and enhances user experience through intelligent recommendations. :contentReference[oaicite:4]{index=4}
