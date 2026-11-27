async function api(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

async function demoRest() {
  document.getElementById("demo-output").textContent = JSON.stringify(await api("/api/students"), null, 2);
}

async function demoGraphql() {
  const response = await fetch("/graphql", {method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({query:"{ students { id matricule nom prenom } }"})});
  document.getElementById("demo-output").textContent = JSON.stringify(await response.json(), null, 2);
}

async function loadEntityList() {
  const node = document.getElementById("entity-list");
  if (!node) return;
  const resource = node.dataset.resource;
  const data = await api("/api/" + resource);
  node.innerHTML = `<table class="table table-striped"><thead><tr>${Object.keys(data[0] || {}).map(k => `<th>${k}</th>`).join("")}</tr></thead><tbody>${data.map(row => `<tr>${Object.values(row).map(v => `<td>${v}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
}

async function loadStudentResults() {
  const select = document.getElementById("student-result-select");
  if (!select) return;
  const students = await api("/api/students");
  select.innerHTML = students.map(s => `<option value="${s.id}">${s.matricule} - ${s.nom} ${s.prenom}</option>`).join("");
  const update = async () => {
    const result = await api("/api/students/" + select.value + "/results");
    document.getElementById("result-output").textContent = JSON.stringify(result, null, 2);
  };
  select.addEventListener("change", update);
  if (students.length) update();
}

function showExamples() {
  const operation = document.getElementById("operation").value;
  const examples = {
    list: {rest:"GET /api/students", graphql:"query { students { id nom prenom } }", grpc:"StudentService.ListStudents(ListStudentsRequest())"},
    get: {rest:"GET /api/students/1", graphql:"query { student(id: 1) { id nom prenom } }", grpc:"StudentService.GetStudent(GetStudentRequest(student_id: 1))"},
    average: {rest:"GET /api/students/1/average", graphql:"query { studentResult(id: 1) { average } }", grpc:"ResultService.GetStudentAverage(StudentIdRequest(student_id: 1))"},
    result: {rest:"GET /api/students/1/results", graphql:"query { studentResult(id: 1) { student { nom } average credits validated } }", grpc:"ResultService.GetStudentResult(StudentIdRequest(student_id: 1))"}
  };
  const e = examples[operation];
  document.getElementById("comparison").innerHTML = ["rest","graphql","grpc"].map(k => `<div class="col-md-4"><div class="card p-3 h-100"><h4>${k.toUpperCase()}</h4><pre>${e[k]}</pre></div></div>`).join("");
}

async function runBenchmark() {
  const times = [];
  for (let i = 0; i < 20; i++) {
    const start = performance.now();
    await api("/api/students");
    times.push(performance.now() - start);
  }
  const avg = times.reduce((a,b) => a+b, 0) / times.length;
  document.getElementById("benchmark-output").textContent = `REST: ${avg.toFixed(2)} ms moyenne (20 requêtes)`;
}

document.addEventListener("DOMContentLoaded", () => { loadEntityList(); loadStudentResults(); });
