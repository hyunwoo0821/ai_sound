import { useEffect, useState } from 'react'
import './App.css'
import api from './api/api';

function App() {
  const [status, setStatus] = useState("백엔드 연결 중...");

  useEffect(() => {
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
    </div>
  );
}

export default App;