import os
import streamlit as st
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI


def criar_pesquisador(tema, llm):
    return Agent(
        role='Pesquisador Sênior',
        goal=f'Pesquisar e coletar informações detalhadas sobre o tema: {tema}.',
        backstory=(
            "Você é um especialista em encontrar informações relevantes e atualizadas na web. "
            "Sua habilidade é filtrar o ruído e extrair os fatos essenciais."
        ),
        verbose=False,
        allow_delegation=False,
        llm=llm,
    )


def criar_escritor_tutor(tema, objetivo, llm):
    return Agent(
        role='Escritor e Tutor Pedagógico',
        goal=f'Criar um material didático focado em "{objetivo}" usando informações sobre "{tema}".',
        backstory=(
            "Você é um professor experiente que sabe transformar informações complexas em conteúdos simples e didáticos."
        ),
        verbose=False,
        allow_delegation=False,
        llm=llm,
    )


def criar_tarefas(pesquisador, escritor_tutor, tema, objetivo):
    tarefa_pesquisa = Task(
        description=f'Realizar pesquisa aprofundada sobre "{tema}", focando em conceitos importantes e exemplos.',
        expected_output='Relatório detalhado com informações essenciais coletadas.',
        agent=pesquisador,
    )

    tarefa_material = Task(
        description=(
            f'Criar material de estudo em markdown baseado no relatório da pesquisa, '
            f'com foco no objetivo "{objetivo}".'
        ),
        expected_output='Documento em markdown, claro e didático.',
        agent=escritor_tutor,
        context=[tarefa_pesquisa],
    )

    return tarefa_pesquisa, tarefa_material


def main():
    st.set_page_config(page_title="Agentes para Estudo", page_icon="🎓", layout="wide")
    st.header("🎓 Agentes para Estudo com CrewAI")
    st.write("Informe o tema e o objetivo, e os agentes gerarão um material de estudo para você.")

    tema = st.text_input("Tema de Estudo:", placeholder="Ex: Algoritmos de Machine Learning")
    objetivo = st.text_input("Objetivo Específico:", placeholder="Ex: Entender conceitos básicos e diferenças")
    api_key = st.text_input("Sua Chave de API OpenAI:", type="password", help="Sua chave será usada para chamadas à IA.")

    executar = st.button("Gerar Material de Estudo", disabled=not (tema and objetivo and api_key))

    if executar:
        os.environ["OPENAI_API_KEY"] = api_key
        try:
            with st.spinner("Os agentes estão trabalhando... Isso pode levar alguns minutos. 🧠✨"):
                llm = ChatOpenAI(model='gpt-4-turbo', temperature=0.7)
                pesquisador = criar_pesquisador(tema, llm)
                escritor_tutor = criar_escritor_tutor(tema, objetivo, llm)
                tarefa_pesquisa, tarefa_material = criar_tarefas(pesquisador, escritor_tutor, tema, objetivo)

                crew = Crew(
                    agents=[pesquisador, escritor_tutor],
                    tasks=[tarefa_pesquisa, tarefa_material],
                    process=Process.sequential,
                    verbose=1,
                )

                resultado = crew.kickoff(inputs={'tema': tema, 'objetivo': objetivo})
                st.success("Material de Estudo Gerado com sucesso!")
                st.divider()
                st.markdown(resultado)

        except Exception as e:
            st.error("Ocorreu um erro ao executar os agentes.")
            st.error(str(e))


if __name__ == "__main__":
    main()
