"""
🧪 Algorithm Benchmarking - Side-by-side Testing
Test multiple ML models without changing production code
"""

import streamlit as st
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
import plotly.graph_objects as go
import plotly.figure_factory as ff
from templates.base_page import create_secure_page

context = create_secure_page(
    page_title="Algorithm Benchmarking",
    page_icon="🧪",
    required_role=['admin', 'researcher'],
    module_name='benchmarking'
)

st.title("🧪 Algorithm Benchmarking Lab")
st.markdown("### Compare ML Models Side-by-Side")

# =============================================================================
# LOAD SAMPLE DATASET (Use your actual crop dataset)
# =============================================================================

@st.cache_data
def load_sample_data():
    """Generate sample crop recommendation data"""
    np.random.seed(42)
    n_samples = 2000
    
    data = {
        'N': np.random.randint(0, 140, n_samples),
        'P': np.random.randint(5, 145, n_samples),
        'K': np.random.randint(5, 205, n_samples),
        'temperature': np.random.uniform(8, 44, n_samples),
        'humidity': np.random.uniform(14, 100, n_samples),
        'ph': np.random.uniform(3.5, 9.9, n_samples),
        'rainfall': np.random.uniform(20, 300, n_samples)
    }
    
    # Simulate labels (20 crops)
    crops = ['rice', 'wheat', 'maize', 'chickpea', 'kidneybeans', 'pigeonpeas',
             'mothbeans', 'mungbean', 'blackgram', 'lentil', 'pomegranate',
             'banana', 'mango', 'grapes', 'watermelon', 'muskmelon', 'apple',
             'orange', 'papaya', 'coconut']
    
    data['label'] = np.random.choice(crops, n_samples)
    
    return pd.DataFrame(data)

df = load_sample_data()

st.info(f"📊 **Dataset:** {len(df)} samples, {len(df.columns)-1} features, {df['label'].nunique()} classes")

# =============================================================================
# MODEL SELECTION
# =============================================================================

st.markdown("---")
st.header("1️⃣ Select Models to Compare")

col1, col2, col3 = st.columns(3)

with col1:
    use_rf = st.checkbox("✅ Random Forest", value=True)
    use_dt = st.checkbox("Decision Tree", value=True)

with col2:
    use_svm = st.checkbox("SVM (Linear)", value=False)
    use_knn = st.checkbox("K-Nearest Neighbors", value=True)

with col3:
    use_nb = st.checkbox("Naive Bayes", value=True)

# =============================================================================
# TRAIN AND EVALUATE
# =============================================================================

if st.button("🚀 Run Benchmark", type="primary", use_container_width=True):
    
    with st.spinner("Training models..."):
        
        # Prepare data
        X = df.drop('label', axis=1)
        y = df['label']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        results = []
        confusion_matrices = {}
        
        # Random Forest
        if use_rf:
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            results.append({
                'Model': 'Random Forest',
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred, average='weighted'),
                'Recall': recall_score(y_test, y_pred, average='weighted'),
                'F1-Score': f1_score(y_test, y_pred, average='weighted')
            })
            confusion_matrices['Random Forest'] = confusion_matrix(y_test, y_pred)
        
        # Decision Tree
        if use_dt:
            model = DecisionTreeClassifier(random_state=42)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            results.append({
                'Model': 'Decision Tree',
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred, average='weighted'),
                'Recall': recall_score(y_test, y_pred, average='weighted'),
                'F1-Score': f1_score(y_test, y_pred, average='weighted')
            })
            confusion_matrices['Decision Tree'] = confusion_matrix(y_test, y_pred)
        
        # SVM
        if use_svm:
            model = SVC(kernel='linear', random_state=42)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            results.append({
                'Model': 'SVM',
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred, average='weighted'),
                'Recall': recall_score(y_test, y_pred, average='weighted'),
                'F1-Score': f1_score(y_test, y_pred, average='weighted')
            })
            confusion_matrices['SVM'] = confusion_matrix(y_test, y_pred)
        
        # KNN
        if use_knn:
            model = KNeighborsClassifier(n_neighbors=5)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            results.append({
                'Model': 'KNN',
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred, average='weighted'),
                'Recall': recall_score(y_test, y_pred, average='weighted'),
                'F1-Score': f1_score(y_test, y_pred, average='weighted')
            })
            confusion_matrices['KNN'] = confusion_matrix(y_test, y_pred)
        
        # Naive Bayes
        if use_nb:
            model = GaussianNB()
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            results.append({
                'Model': 'Naive Bayes',
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred, average='weighted'),
                'Recall': recall_score(y_test, y_pred, average='weighted'),
                'F1-Score': f1_score(y_test, y_pred, average='weighted')
            })
            confusion_matrices['Naive Bayes'] = confusion_matrix(y_test, y_pred)
        
        # Display results
        st.markdown("---")
        st.header("2️⃣ Benchmark Results")
        
        df_results = pd.DataFrame(results)
        df_results = df_results.sort_values('Accuracy', ascending=False)
        
        # Convert to percentage
        for col in ['Accuracy', 'Precision', 'Recall', 'F1-Score']:
            df_results[col] = (df_results[col] * 100).round(2)
        
        st.dataframe(df_results, use_container_width=True)
        
        # Winner
        winner = df_results.iloc[0]
        st.success(f"🏆 **Best Model:** {winner['Model']} (Accuracy: {winner['Accuracy']}%)")
        
        # Comparison chart
        fig = go.Figure()
        
        for metric in ['Accuracy', 'Precision', 'Recall', 'F1-Score']:
            fig.add_trace(go.Bar(
                name=metric,
                x=df_results['Model'],
                y=df_results[metric],
                text=df_results[metric],
                textposition='auto'
            ))
        
        fig.update_layout(
            title="Model Performance Comparison",
            xaxis_title="Model",
            yaxis_title="Score (%)",
            barmode='group',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Confusion matrices
        st.markdown("---")
        st.header("3️⃣ Confusion Matrices")
        
        for model_name, cm in confusion_matrices.items():
            st.subheader(f"{model_name}")
            
            # Normalize confusion matrix
            cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
            cm_normalized = (cm_normalized * 100).round(1)
            
            # Create heatmap
            fig = go.Figure(data=go.Heatmap(
                z=cm_normalized,
                colorscale='Greens',
                text=cm_normalized,
                texttemplate='%{text}%',
                textfont={"size": 10}
            ))
            
            fig.update_layout(
                title=f"{model_name} - Normalized Confusion Matrix",
                xaxis_title="Predicted",
                yaxis_title="Actual",
                height=600
            )
            
            st.plotly_chart(fig, use_container_width=True)
