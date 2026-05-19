import os

import streamlit as st
from dotenv import load_dotenv

from gpt_service import analyze_resume
from parser import extract_text_from_pdf
from scoring import calculate_weighted_score
from storage import load_history, save_result


load_dotenv()

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

st.set_page_config(
    page_title="ИИ-прескоринг кандидатов",
    page_icon="🧑‍💼",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stMetric {
            border: 1px solid #e6e6e6;
            border-radius: 12px;
            padding: 15px;
            background-color: #fafafa;
        }
        .block-container {
            padding-top: 2rem;
        }
        footer {
            visibility: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧑‍💼 ИИ-ассистент для прескоринга кандидатов")
st.write("Прототип HR-инструмента для анализа PDF-резюме относительно вакансии.")


with st.sidebar:
    st.header("⚙️ Настройки анализа")

    model_options = [
        DEFAULT_MODEL,
        "gpt-4.1-mini",
        "gpt-4o-mini",
    ]

    model_name = st.selectbox(
        "Модель для анализа",
        options=list(dict.fromkeys(model_options)),
    )

    st.subheader("Веса оценки")

    hard_weight = st.slider("Hard skills", 0, 100, 50)
    experience_weight = st.slider("Experience", 0, 100, 35)
    soft_weight = st.slider("Soft skills", 0, 100, 15)

    total_weight = hard_weight + experience_weight + soft_weight

    if total_weight != 100:
        st.error(f"Сумма весов должна быть 100%. Сейчас: {total_weight}%")
    else:
        st.success("Сумма весов: 100%")


tab_analysis, tab_history = st.tabs(["Анализ кандидата", "История кандидатов"])


with tab_analysis:
    candidate_name = st.text_input("Имя кандидата")

    vacancy_text = st.text_area(
        "Описание вакансии",
        height=220,
        placeholder="Вставьте сюда текст вакансии...",
    )

    uploaded_file = st.file_uploader(
        "Загрузите PDF-резюме",
        type=["pdf"],
    )

    analyze_button = st.button("Проанализировать кандидата", type="primary")

    if analyze_button:
        if not candidate_name:
            st.warning("Введите имя кандидата.")
        elif not vacancy_text:
            st.warning("Введите описание вакансии.")
        elif uploaded_file is None:
            st.warning("Загрузите PDF-резюме.")
        elif total_weight != 100:
            st.warning("Исправьте веса: сумма должна быть 100%.")
        else:
            with st.spinner("Извлекаю текст из PDF и анализирую резюме..."):
                resume_text = extract_text_from_pdf(uploaded_file)

                result = analyze_resume(
                    vacancy_text=vacancy_text,
                    resume_text=resume_text,
                    model_name=model_name,
                )

                final_score = calculate_weighted_score(
                    hard_skills_score=result["hard_skills_score"],
                    experience_score=result["experience_score"],
                    soft_skills_score=result["soft_skills_score"],
                    hard_weight=hard_weight,
                    experience_weight=experience_weight,
                    soft_weight=soft_weight,
                )

                result["score"] = final_score

                save_result(
                    candidate_name=candidate_name,
                    vacancy=vacancy_text,
                    model_name=model_name,
                    result=result,
                )

            st.success("Анализ завершён")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Итоговый score", f"{result['score']}/100")
            col2.metric("Hard skills", f"{result['hard_skills_score']}/100")
            col3.metric("Experience", f"{result['experience_score']}/100")
            col4.metric("Soft skills", f"{result['soft_skills_score']}/100")

            st.divider()

            st.subheader("Краткий вывод")
            st.write(result["summary"])

            col_strengths, col_weaknesses = st.columns(2)

            with col_strengths:
                st.subheader("Сильные стороны")
                for item in result["strengths"]:
                    st.write(f"✅ {item}")

            with col_weaknesses:
                st.subheader("Слабые стороны")
                for item in result["weaknesses"]:
                    st.write(f"⚠️ {item}")

            st.subheader("Недостающие навыки")
            for item in result["missing_skills"]:
                st.write(f"➖ {item}")

            with st.expander("Показать сырой JSON результата"):
                st.json(result)


with tab_history:
    st.subheader("История анализов")

    history_df = load_history()

    if history_df.empty:
        st.info("История пока пустая.")
    else:
        st.dataframe(history_df, use_container_width=True)

        csv = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Скачать историю CSV",
            data=csv,
            file_name="history.csv",
            mime="text/csv",
        )