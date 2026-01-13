import { useEffect, useState } from 'react'
import './App.css'
import api from './api/api';

function App() {
  const [status, setStatus] = useState("백엔드 연결 중...");

  useEffect(() => {
    console.log("BASE URL =", import.meta.env.VITE_API_BASE_URL);

    api.get("/ai/health")
      .then((res) => {
        console.log("FULL RESPONSE 👉", res.data);
        setStatus(`AI 응답: ${JSON.stringify(res.data)}`);
      })
      .catch((err) => {
        setStatus("AI 연결 실패 ❌");
        console.error(err);
      });
}, []);

  return (
    <div style={{ padding: "40px", fontSize: "20px" }}>
      <h1>React ↔ Spring ↔ AI 연동 테스트</h1>
      <p>{status}</p>
      <h1>AI UCS Platform v1 🚀 auto deploy test</h1>
    </div>
  );
}

export default App;