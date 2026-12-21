**Final Project Description :**



**1. General Description**

The Final Machine Learning Project is designed to demonstrate the student's ability to conduct a complete, end-to-end machine learning workflow, starting from data collection and preparation and progressing through exploratory data analysis, machine learning model development, evaluation, interpretation, and presentation of results.

The project consists of **two main parts**:

1. **Part I — Data Preprocessing and Exploratory Data Analysis**
2. **Part II — Machine Learning Modeling and Evaluation**

The student is expected to work with a real-world dataset or datasets and demonstrate appropriate analytical and technical decisions throughout the project. The complete workflow must be documented in a clear and reproducible manner.

The final project is an individual project and must be completed independently by each student. The project should demonstrate the student’s ability to apply the knowledge and practical skills acquired throughout the course to a selected problem or dataset.

The project consists of two mandatory components:

Written Component — a structured project report describing the problem, methodology, data preprocessing, analysis, modeling, results, evaluation, and conclusions. The report must be accompanied by the corresponding Jupyter Notebook(s) containing the implemented analysis and machine learning models.

Oral Defense— an individual presentation of the project, followed by an oral defense during which the student explains the methodology, justifies the selected approaches, presents the results, and answers questions from the instructor/assessment committee.

**Both components are mandatory and will be considered in the final project assessment.&#xA0;**



**Part I — Data Preprocessing and Exploratory Data Analysis**

**2. Objective**

The objective of Part I is to demonstrate proficient skills in **data acquisition, data understanding, data cleaning, preprocessing, transformation, and exploratory data analysis (EDA)**.

This part focuses exclusively on preparing and understanding the data. **Machine learning model development is not required in Part I.**

The student should demonstrate the ability to transform raw, potentially incomplete or inconsistent data into a reliable and analysis-ready dataset.

**3. Main Tasks**

**3.1 Data Collection**

The student should collect data from one or more appropriate sources, such as:

- Public datasets
- Kaggle
- Government/open-data portals
- APIs
- Web scraping
- Databases
- Multiple heterogeneous data sources

The project should clearly identify the data sources and explain why the selected data are appropriate for the problem.

**3.2 Data Understanding**

The student should provide an initial overview of the dataset, including:

- Number of observations and features
- Feature names and descriptions
- Data types
- Categorical and numerical variables
- Target variable, if applicable
- Dataset structure
- Basic statistical characteristics
- Potential data-quality issues

**3.3 Data Cleaning**

The student should identify and appropriately handle data-quality problems, including, where applicable:

- Missing values
- Duplicate records
- Incorrect data types
- Inconsistent formats
- Invalid values
- Outliers
- Inconsistent categorical values
- Data-entry errors

The student must **justify the selected cleaning techniques** rather than applying preprocessing operations without explanation.

**3.4 Data Transformation and Preprocessing**

Appropriate preprocessing techniques should be applied, depending on the characteristics of the dataset.

Possible techniques include:

- Encoding categorical variables
- Feature scaling and normalization
- Data transformation
- Date/time processing
- Text preprocessing, when relevant
- Feature aggregation
- Feature selection
- Handling imbalanced data
- Removing irrelevant variables
- Creating derived variables

**3.5 Exploratory Data Analysis**

The student should perform a comprehensive EDA to identify patterns, relationships, distributions, trends, and anomalies within the data.

The analysis should include appropriate:

- Univariate analysis
- Bivariate analysis
- Multivariate analysis
- Distribution analysis
- Correlation analysis
- Group-based analysis
- Trend analysis, where applicable

Visualization techniques should be used to communicate the findings effectively.

Examples include:

- Histograms
- Box plots
- Bar charts
- Scatter plots
- Line charts
- Heatmaps
- Pair plots
- Other domain-specific visualizations

**3.6 Analytical Findings**

The student should summarize the most important findings obtained from the EDA.

The analysis should answer questions such as:

- What are the main characteristics of the data?
- Which variables appear to be important?
- Are there strong relationships between variables?
- Are there unusual observations or patterns?
- Are there potential data-quality problems?
- What insights can be obtained from the dataset?

These findings should subsequently inform the machine learning stage.



**Part II — Machine Learning Modeling and Evaluation**

**4. Objective**

The objective of Part II is to demonstrate comprehensive knowledge and practical skills in **machine learning model development**, including problem formulation, model selection, training, evaluation, comparison, and interpretation.

Building upon the dataset prepared in Part I, the student will develop and compare multiple machine learning models and select the most appropriate model based on relevant evaluation criteria.

**5. Main Tasks**

**5.1 Problem Definition**

The student must clearly formulate the machine learning problem.

Depending on the selected project, this may involve:

- Classification
- Regression
- Clustering
- Dimensionality reduction
- Other appropriate machine learning tasks

The student should clearly define:

- The problem statement
- Input features
- Target variable, where applicable
- Type of machine learning problem
- Expected outcome
- Evaluation strategy

**5.2 Dataset Preparation for Modeling**

The student should prepare the dataset for machine learning, including:

- Selection of relevant features
- Feature engineering, where appropriate
- Encoding
- Scaling
- Train/validation/test splitting
- Handling class imbalance, if applicable

The student must demonstrate awareness of **data leakage** and ensure that preprocessing procedures are correctly applied to training and evaluation data.

**5.3 Model Selection**

The student should select and implement **multiple appropriate machine learning algorithms**.

For example, for a classification problem:

- Logistic Regression
- Decision Tree
- Random Forest
- k-Nearest Neighbors
- Support Vector Machine
- Naive Bayes
- Gradient Boosting

For a regression problem:

- Linear Regression
- Ridge/Lasso Regression
- Decision Tree Regressor
- Random Forest Regressor
- Gradient Boosting Regressor
- Support Vector Regression

The selected algorithms should be justified based on the characteristics of the problem and dataset.

**5.4 Model Training**

The selected models should be trained using the prepared training dataset.

Where appropriate, the student should investigate:

- Baseline performance
- Hyperparameter selection
- Cross-validation
- Model optimization
- Feature selection
- Regularization
- Class balancing

**5.5 Model Evaluation**

Models must be evaluated using appropriate performance metrics.

For **classification**, possible metrics include:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Confusion Matrix

For **regression**, possible metrics include:

- MAE
- MSE
- RMSE
- R²
- MAPE, where appropriate

The selected metrics must be justified according to the characteristics of the problem.

**5.6 Model Comparison**

The student should compare the developed models systematically.

The comparison should include:

- Model performance
- Training characteristics
- Generalization performance
- Computational considerations, where relevant
- Advantages and limitations of each model

A comparison table should be provided to clearly demonstrate the differences between models.

**5.7 Best Model Selection**

Based on the evaluation results, the student must identify the **best-performing model**.

The selection should not rely solely on one metric. The student should explain why the selected model is the most appropriate solution for the particular problem.

**5.8 Model Interpretation**

The student should interpret the final model and its results.

Depending on the selected algorithm, this may include:

- Feature importance
- Model coefficients
- Confusion matrix interpretation
- Prediction errors
- Residual analysis
- Decision-tree interpretation
- Explainable AI techniques, where appropriate

The student should explain the practical meaning of the model's results rather than presenting performance metrics alone.



**6. Required Final Deliverables**

The final project should include the following components:

**6.1 Jupyter Notebook**

The notebook must contain the complete analytical workflow:

**Data Collection → Data Understanding → Data Cleaning → Preprocessing → EDA → Feature Engineering → Model Training → Model Evaluation → Model Comparison → Final Model**

The code should be:

- Structured
- Readable
- Commented where necessary
- Reproducible
- Supported by appropriate visualizations and explanations

**6.2 Technical Report**

The final report Formatting style: APA 7th

The final report should contain, at minimum:

1. Introduction
2. Problem Statement
3. Objectives
4. Data Sources
5. Dataset Description
6. Data Preprocessing
7. Exploratory Data Analysis
8. Machine Learning Methodology
9. Model Development
10. Model Evaluation
11. Model Comparison
12. Best Model Selection
13. Model Interpretation
14. Conclusions
15. Limitations
16. Future Work
17. References

**6.3 Final Presentation**

The student must prepare a presentation summarizing the project and defending the methodology and results.

The presentation should emphasize:

- Problem and motivation
- Dataset
- Data preprocessing
- Key EDA findings
- Machine learning approaches
- Model comparison
- Best model
- Performance
- Interpretation
- Conclusions