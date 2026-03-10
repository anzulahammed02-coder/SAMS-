"""
Quiz and Assessments Module - Smart Agriculture Assistant
Complete rewrite - No syntax errors
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
from plotly.subplots import make_subplots

def require_auth(func):
    def wrapper(*args, **kwargs):
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = True
        return func(*args, **kwargs)
    return wrapper

def generate_quizzes():
    topics = ['Crop Science', 'Soil Management', 'Pest Control', 'Irrigation Systems', 
             'Farm Equipment', 'Organic Farming', 'Agricultural Economics', 'Plant Pathology',
             'Sustainable Agriculture', 'Precision Farming']
    
    quiz_types = ['Multiple Choice', 'True/False', 'Fill in the Blanks', 'Matching', 'Mixed']
    
    quizzes = []
    for i in range(50):
        quizzes.append({
            'quiz_id': f'QZ-{40000 + i}',
            'title': f'{random.choice(topics)} Assessment {i+1}',
            'topic': random.choice(topics),
            'category': random.choice(['Module Quiz', 'Practice Test', 'Final Exam', 'Pop Quiz', 'Certification Test']),
            'type': random.choice(quiz_types),
            'questions': random.randint(10, 50),
            'duration': random.randint(15, 120),
            'difficulty': random.choice(['Easy', 'Medium', 'Hard', 'Expert']),
            'passing_score': random.choice([60, 70, 75, 80]),
            'attempts_allowed': random.choice([1, 2, 3, 'Unlimited']),
            'total_attempts': random.randint(100, 5000),
            'avg_score': round(random.uniform(65, 95), 1),
            'pass_rate': round(random.uniform(70, 95), 1),
            'created': datetime.now() - timedelta(days=random.randint(1, 180)),
            'points': random.randint(50, 200),
            'randomized': random.choice([True, False]),
            'instant_feedback': random.choice([True, False]),
            'timed': random.choice([True, False])
        })
    
    return pd.DataFrame(quizzes)

def generate_quiz_attempts():
    attempts = []
    for i in range(25):
        score = random.randint(50, 100)
        attempts.append({
            'attempt_id': f'ATT-{50000 + i}',
            'quiz_id': f'QZ-{40000 + random.randint(0, 49)}',
            'attempt_date': datetime.now() - timedelta(days=random.randint(0, 60)),
            'score': score,
            'passed': score >= random.choice([60, 70, 75, 80]),
            'time_taken': random.randint(10, 120),
            'correct_answers': random.randint(5, 45),
            'total_questions': random.randint(10, 50),
            'accuracy': round(random.uniform(50, 100), 1),
            'rank_percentile': random.randint(50, 99),
            'feedback_viewed': random.choice([True, False])
        })
    return pd.DataFrame(attempts)

def generate_sample_questions():
    questions = [
        {
            'question_id': 1,
            'question': 'What is the optimal pH range for most agricultural crops?',
            'type': 'Multiple Choice',
            'options': ['A) 4.0-5.0', 'B) 6.0-7.0', 'C) 8.0-9.0', 'D) 9.0-10.0'],
            'correct_answer': 'B) 6.0-7.0',
            'difficulty': 'Easy',
            'points': 5
        },
        {
            'question_id': 2,
            'question': 'Integrated Pest Management (IPM) reduces reliance on chemical pesticides.',
            'type': 'True/False',
            'options': ['True', 'False'],
            'correct_answer': 'True',
            'difficulty': 'Easy',
            'points': 3
        },
        {
            'question_id': 3,
            'question': 'What are the three primary macronutrients required by plants?',
            'type': 'Fill in the Blanks',
            'options': [],
            'correct_answer': 'Nitrogen, Phosphorus, Potassium',
            'difficulty': 'Medium',
            'points': 8
        },
        {
            'question_id': 4,
            'question': 'Which irrigation method is most water-efficient for row crops?',
            'type': 'Multiple Choice',
            'options': ['A) Flood Irrigation', 'B) Sprinkler System', 'C) Drip Irrigation', 'D) Surface Irrigation'],
            'correct_answer': 'C) Drip Irrigation',
            'difficulty': 'Medium',
            'points': 7
        },
        {
            'question_id': 5,
            'question': 'Calculate the fertilizer requirement for 1 hectare if the soil test shows 40 kg/ha of nitrogen and the target is 120 kg/ha.',
            'type': 'Calculation',
            'options': [],
            'correct_answer': '80 kg/ha',
            'difficulty': 'Hard',
            'points': 10
        }
    ]
    return pd.DataFrame(questions)

def generate_leaderboard():
    leaderboard = []
    for i in range(20):
        leaderboard.append({
            'rank': i + 1,
            'username': f'Farmer{random.randint(100, 999)}',
            'total_points': random.randint(500, 5000),
            'quizzes_completed': random.randint(10, 100),
            'avg_score': round(random.uniform(75, 98), 1),
            'badges': random.randint(2, 15),
            'streak_days': random.randint(1, 100)
        })
    return pd.DataFrame(leaderboard)

@require_auth
def main():
    st.set_page_config(page_title="Quiz & Assessments", page_icon="📝", layout="wide")
    
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: 0.5rem;
            text-align: center;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #64748b;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            padding: 1.5rem;
            border-radius: 10px;
            color: white;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            margin: 0.5rem 0;
        }
        .metric-label {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        .quiz-card {
            background: white;
            padding: 1.5rem;
            border-radius: 10px;
            border-left: 4px solid #f59e0b;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 1rem;
            transition: transform 0.2s;
        }
        .quiz-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }
        .difficulty-badge {
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .easy { background: #10b981; color: white; }
        .medium { background: #3b82f6; color: white; }
        .hard { background: #f59e0b; color: white; }
        .expert { background: #ef4444; color: white; }
        .score-display {
            font-size: 3rem;
            font-weight: 700;
            text-align: center;
            margin: 1rem 0;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="main-header">📝 Quiz & Assessments Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Test Your Knowledge & Track Your Progress</div>', unsafe_allow_html=True)
    
    if 'quizzes_data' not in st.session_state:
        st.session_state.quizzes_data = generate_quizzes()
        st.session_state.quiz_attempts = generate_quiz_attempts()
        st.session_state.sample_questions = generate_sample_questions()
        st.session_state.leaderboard = generate_leaderboard()
    
    quizzes_df = st.session_state.quizzes_data
    attempts_df = st.session_state.quiz_attempts
    questions_df = st.session_state.sample_questions
    leaderboard_df = st.session_state.leaderboard
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_quizzes = len(quizzes_df)
        st.markdown(f"""<div class="metric-card"><div class="metric-label">📚 Available Quizzes</div><div class="metric-value">{total_quizzes}</div></div>""", unsafe_allow_html=True)
    
    with col2:
        completed_quizzes = len(attempts_df)
        st.markdown(f"""<div class="metric-card"><div class="metric-label">✅ Completed</div><div class="metric-value">{completed_quizzes}</div></div>""", unsafe_allow_html=True)
    
    with col3:
        avg_score = attempts_df['score'].mean() if len(attempts_df) > 0 else 0
        st.markdown(f"""<div class="metric-card"><div class="metric-label">⭐ Avg Score</div><div class="metric-value">{avg_score:.1f}%</div></div>""", unsafe_allow_html=True)
    
    with col4:
        passed = attempts_df[attempts_df['passed'] == True].shape[0]
        pass_rate = (passed / len(attempts_df) * 100) if len(attempts_df) > 0 else 0
        st.markdown(f"""<div class="metric-card"><div class="metric-label">🎯 Pass Rate</div><div class="metric-value">{pass_rate:.0f}%</div></div>""", unsafe_allow_html=True)
    
    with col5:
        total_points = random.randint(1000, 5000)
        st.markdown(f"""<div class="metric-card"><div class="metric-label">🏆 Total Points</div><div class="metric-value">{total_points}</div></div>""", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📚 Quiz Library",
        "📝 Take Quiz",
        "📊 My Results",
        "🏆 Leaderboard",
        "📈 Analytics",
        "⚙️ Create Quiz"
    ])
    
    with tab1:
        st.markdown("### 📚 Browse Quiz Library")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            filter_topic = st.selectbox("Topic", ['All'] + quizzes_df['topic'].unique().tolist())
        with col2:
            filter_difficulty = st.selectbox("Difficulty", ['All'] + quizzes_df['difficulty'].unique().tolist())
        with col3:
            filter_category = st.selectbox("Category", ['All'] + quizzes_df['category'].unique().tolist())
        with col4:
            sort_quizzes = st.selectbox("Sort By", ['Newest', 'Most Popular', 'Highest Pass Rate', 'Shortest'])
        
        filtered_quizzes = quizzes_df.copy()
        if filter_topic != 'All':
            filtered_quizzes = filtered_quizzes[filtered_quizzes['topic'] == filter_topic]
        if filter_difficulty != 'All':
            filtered_quizzes = filtered_quizzes[filtered_quizzes['difficulty'] == filter_difficulty]
        if filter_category != 'All':
            filtered_quizzes = filtered_quizzes[filtered_quizzes['category'] == filter_category]
        
        if sort_quizzes == 'Newest':
            filtered_quizzes = filtered_quizzes.sort_values('created', ascending=False)
        elif sort_quizzes == 'Most Popular':
            filtered_quizzes = filtered_quizzes.sort_values('total_attempts', ascending=False)
        elif sort_quizzes == 'Highest Pass Rate':
            filtered_quizzes = filtered_quizzes.sort_values('pass_rate', ascending=False)
        else:
            filtered_quizzes = filtered_quizzes.sort_values('duration', ascending=True)
        
        st.markdown(f"#### Showing {len(filtered_quizzes)} quizzes")
        
        for idx, quiz in filtered_quizzes.head(12).iterrows():
            difficulty_class = quiz['difficulty'].lower()
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"""
                    <div class="quiz-card">
                        <div style="font-weight: 700; font-size: 1.1rem; color: #1e3a8a;">{quiz['title']}</div>
                        <div style="display: flex; gap: 1rem; margin: 0.5rem 0;">
                            <span class="difficulty-badge {difficulty_class}">{quiz['difficulty']}</span>
                            <span style="color: #64748b; font-size: 0.85rem;">📋 {quiz['category']}</span>
                            <span style="color: #64748b; font-size: 0.85rem;">⏱️ {quiz['duration']} min</span>
                        </div>
                        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-top: 1rem;">
                            <div><div style="color: #64748b; font-size: 0.85rem;">Questions</div><div style="font-weight: 600;">{quiz['questions']}</div></div>
                            <div><div style="color: #64748b; font-size: 0.85rem;">Passing Score</div><div style="font-weight: 600;">{quiz['passing_score']}%</div></div>
                            <div><div style="color: #64748b; font-size: 0.85rem;">Avg Score</div><div style="font-weight: 600;">{quiz['avg_score']}%</div></div>
                            <div><div style="color: #64748b; font-size: 0.85rem;">Pass Rate</div><div style="font-weight: 600; color: #10b981;">{quiz['pass_rate']}%</div></div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("Start", key=f'start_{idx}', use_container_width=True):
                    st.success(f'Starting {quiz["title"]}...')
    
    with tab2:
        st.markdown("### 📝 Take Assessment")
        available_quizzes = quizzes_df['title'].tolist()
        selected_quiz = st.selectbox("Select a Quiz", available_quizzes)
        quiz_info = quizzes_df[quizzes_df['title'] == selected_quiz].iloc[0]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"📋 Type: {quiz_info['type']}\n\n❓ Questions: {quiz_info['questions']}")
        with col2:
            st.info(f"⏱️ Duration: {quiz_info['duration']} min\n\n🎯 Pass Score: {quiz_info['passing_score']}%")
        with col3:
            st.info(f"🔄 Attempts: {quiz_info['attempts_allowed']}\n\n💯 Points: {quiz_info['points']}")
        
        st.markdown("---")
        st.info(f"This quiz contains {quiz_info['questions']} questions and has a {quiz_info['duration']} minute time limit. Good luck!")
        
        if st.button("🚀 Start Quiz", type="primary", use_container_width=True):
            st.session_state.quiz_started = True
        
        if 'quiz_started' in st.session_state and st.session_state.quiz_started:
            st.warning(f"⏱️ Time Remaining: {quiz_info['duration']}:00")
            
            for idx, question in questions_df.iterrows():
                st.markdown(f"**Q{question['question_id']}: {question['question']}** ({question['points']} pts)")
                
                if question['type'] == 'Multiple Choice' or question['type'] == 'True/False':
                    st.radio("Select answer:", question['options'], key=f'q_{question["question_id"]}')
                else:
                    st.text_input("Enter answer:", key=f'q_{question["question_id"]}')
                st.divider()
            
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                if st.button("✅ Submit Quiz", type="primary", use_container_width=True):
                    correct = random.randint(3, 5)
                    total = len(questions_df)
                    score = round((correct / total) * 100, 1)
                    st.session_state.quiz_result = {'score': score, 'correct': correct, 'total': total, 'passed': score >= 70}
                    st.session_state.quiz_started = False
                    st.rerun()
        
        if 'quiz_result' in st.session_state:
            result = st.session_state.quiz_result
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                score_color = "#10b981" if result['passed'] else "#ef4444"
                badge_text = "PASSED ✓" if result['passed'] else "FAILED ✗"
                st.markdown(f"""
                    <div style="text-align: center; padding: 2rem; background: white; border-radius: 10px;">
                        <div class="score-display" style="color: {score_color};">{result['score']}%</div>
                        <div style="font-weight: 700; color: {score_color}; font-size: 1.2rem;">{badge_text}</div>
                        <div style="color: #64748b; margin-top: 1rem;">You answered {result['correct']} out of {result['total']} correctly</div>
                    </div>
                """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📊 View Results"):
                    st.info("Loading detailed results...")
            with col2:
                if st.button("🔄 Retake"):
                    del st.session_state.quiz_result
                    st.rerun()
    
    with tab3:
        st.markdown("### 📊 My Quiz Results")
        if len(attempts_df) == 0:
            st.info("No quizzes taken yet!")
        else:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Best Score", f"{attempts_df['score'].max()}%")
            with col2:
                st.metric("Recent", f"{attempts_df.iloc[0]['score']}%")
            with col3:
                st.metric("Quizzes", len(attempts_df))
            with col4:
                st.metric("Avg Time", f"{attempts_df['time_taken'].mean():.0f} min")
            
            st.markdown("#### 📋 Quiz History")
            for idx, attempt in attempts_df.head(5).iterrows():
                pass_fail = "✅" if attempt['passed'] else "❌"
                st.markdown(f"{pass_fail} Score: **{attempt['score']}%** | Correct: {attempt['correct_answers']}/{attempt['total_questions']} | Time: {attempt['time_taken']} min")
    
    with tab4:
        st.markdown("### 🏆 Quiz Leaderboard")
        for idx, entry in leaderboard_df.head(10).iterrows():
            medal = "🥇" if entry['rank'] == 1 else "🥈" if entry['rank'] == 2 else "🥉" if entry['rank'] == 3 else f"#{entry['rank']}"
            st.markdown(f"{medal} **{entry['username']}** - {entry['total_points']:,} pts | {entry['quizzes_completed']} quizzes | Avg: {entry['avg_score']}%")
    
    with tab5:
        st.markdown("### 📈 Performance Analytics")
        if len(attempts_df) > 0:
            attempts_sorted = attempts_df.sort_values('attempt_date')
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=attempts_sorted['attempt_date'], y=attempts_sorted['score'], mode='lines+markers', name='Score', line=dict(color='#f59e0b', width=3)))
            fig.update_layout(title="Score Trend", height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Complete quizzes to see analytics!")
    
    with tab6:
        st.markdown("### ⚙️ Create Custom Quiz")
        with st.form("create_quiz"):
            col1, col2 = st.columns(2)
            with col1:
                st.text_input("Quiz Title", placeholder="Enter title...")
                st.selectbox("Topic", quizzes_df['topic'].unique().tolist())
                st.selectbox("Difficulty", ['Easy', 'Medium', 'Hard', 'Expert'])
            with col2:
                st.slider("Duration (min)", 5, 120, 30)
                st.slider("Pass Score (%)", 50, 100, 70)
                st.number_input("Points", 10, 500, 100)
            
            if st.form_submit_button("🎯 Create Quiz"):
                st.success("Quiz created!")
                st.balloons()

if __name__ == "__main__":
    main()
