import React, { useState } from 'react';
import './App.css';

function App() {
  const [file, setFile] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    setError(null);
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    } else {
      setFile(null);
    }
  };

  const handleAnalyze = async () => {
    setError(null);
    setResult(null);

    // Validação
    if (!file) {
      setError("Por favor, selecione um arquivo para começar a análise.");
      return;
    }

    // Iniciando o carregamento
    setLoading(true);

    try {
      if (file.type !== "application/pdf") {
        throw new Error("O formato suportado é apenas PDF.");
      }

      const formData = new FormData();
      formData.append("file", file);

      // 1. Envia documento para Upload e inicia o Background Task no FastAPI
      const uploadRes = await fetch("http://localhost:8000/api/v1/documents/upload", {
        method: "POST",
        body: formData,
      });

      if (!uploadRes.ok) {
        const errData = await uploadRes.json();
        throw new Error(errData.detail || "Falha na comunicação com o servidor.");
      }

      const docData = await uploadRes.json();
      const docId = docData.id;

      let isConcluido = false;

      // 2. Polling: Checa o status do documento a cada 2 segundos esperando o OCR terminar
      while (!isConcluido) {
        await new Promise((resolve) => setTimeout(resolve, 2000));

        const statusRes = await fetch(`http://localhost:8000/api/v1/documents/${docId}`);
        if (!statusRes.ok) throw new Error("Erro ao verificar status do documento.");

        const statusData = await statusRes.json();

        if (statusData.status === "ERRO") {
          throw new Error(statusData.error_message || "Erro no processamento do OCR.");
        }

        if (statusData.status === "CONCLUIDO") {
          isConcluido = true;
        }
      }

      // 3. Status Concluído! Busca o resultado da Análise no banco
      const analysisRes = await fetch(`http://localhost:8000/api/v1/analysis/${docId}`);
      if (!analysisRes.ok) throw new Error("Erro ao coletar resultados da análise.");

      const data = await analysisRes.json();

      setResult({
        aluno: data.student_name,
        matricula: data.matricula,
        curso: data.course_name,
        required_credits: data.required_credits,
        fulfilled_credits: data.fulfilled_credits,
        required_hours: data.required_hours,
        fulfilled_hours: data.fulfilled_hours,
        status: "PROCESSADO COM SUCESSO",
        disciplinasFaltantes: data.pending_disciplines.map(d =>
          `${d.discipline_code ? d.discipline_code + ' - ' : ''}${d.discipline_name}`
        )
      });

    } catch (err) {
      setError(err.message || "Erro inesperado ao processar arquivo.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="card">
        <h1 className="title">Analisador de Histórico UFAC</h1>
        <p className="subtitle">Faça o upload do seu histórico escolar em formato PDF.</p>

        <div className="upload-container">
          <input
            type="file"
            id="file-upload"
            className="file-input"
            accept="application/pdf"
            onChange={handleFileChange}
            disabled={loading}
          />
          <label htmlFor="file-upload" className={`file-label ${file ? 'has-file' : ''}`}>
            <span className="icon">📄</span>
            <span className="file-name">
              {file ? file.name : "Clique para selecionar ou arraste o PDF"}
            </span>
          </label>
        </div>

        {error && <div className="feedback error-msg">{error}</div>}

        <button
          className="btn-primary"
          onClick={handleAnalyze}
          disabled={loading}
        >
          {loading ? (
            <span className="loading-spinner"></span>
          ) : "Analisar documento"}
        </button>

        {loading && (
          <div className="loading-text">Lendo os dados via OCR, por favor aguarde...</div>
        )}

        {result && (
          <div className="result-container fadeIn">
            <h2 className="result-title">Análise Concluída ✓</h2>

            <div className="result-card">
              <p><strong>Aluno:</strong> {result.aluno}</p>
              <p><strong>Matrícula:</strong> {result.matricula}</p>
              <p><strong>Curso:</strong> {result.curso}</p>

              <div className="stats-grid">
                <div className="stat-item">
                  <span className="stat-label">Créditos (Vencidos / Exigidos)</span>
                  <span className="stat-value">{result.fulfilled_credits} / {result.required_credits}</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Horas (Cumpridas / Exigidas)</span>
                  <span className="stat-value">{result.fulfilled_hours}h / {result.required_hours}h</span>
                </div>
              </div>
            </div>

            <h3 className="result-subtitle">Disciplinas Pendentes</h3>
            {result.disciplinasFaltantes && result.disciplinasFaltantes.length > 0 ? (
              <ul className="pendency-list">
                {result.disciplinasFaltantes.map((disc, idx) => (
                  <li key={idx} className="pendency-item">{disc}</li>
                ))}
              </ul>
            ) : (
              <div className="feedback success-msg">Parabéns! Todas as disciplinas foram concluídas!</div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
