const API = 'http://localhost:5000/api';

const GRADE_COLORS = {
  'A+': '#10b981', 'A': '#6366f1', 'B': '#818cf8',
  'C': '#f59e0b',  'D': '#f97316', 'F': '#f43f5e'
};

// Progress bar colours per percentage range
function barColor(pct) {
  if (pct >= 80) return '#10b981';
  if (pct >= 60) return '#6366f1';
  if (pct >= 40) return '#f59e0b';
  return '#f43f5e';
}

// ── State ────────────────────────────────────────────────────────────────────
let allStudents = [];
let gradeChartInstance = null;
let subjectChartInstance = null;
let modalChartInstance = null;

// ── Initialization ───────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initSubjectRows();      // Pre-fill 5 subject rows in the form
  refreshAll();           // Load data from backend
  setTimeout(checkSeedButtonVisibility, 500); // Check after data loads
});

function checkSeedButtonVisibility() {
  // If there are already students, hide the seed button
  const seedBtn = document.getElementById('seed-btn');
  if (seedBtn && allStudents && allStudents.length > 0) {
    seedBtn.style.display = 'none';
  }
}

async function refreshAll() {
  await loadDashboard();
  await loadStudents();
  await loadRankings();
}

// ── Navigation ───────────────────────────────────────────────────────────────
function showView(viewName) {
  // Hide all views
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));

  // Show the target view
  document.getElementById(`view-${viewName}`).classList.add('active');
  document.querySelector(`[data-view="${viewName}"]`).classList.add('active');

  // Update topbar text
  const titles = {
    'dashboard': ['Dashboard', 'Overview of all students'],
    'students':  ['Students', 'All enrolled students'],
    'add-student': ['Add Student', 'Register a new student'],
    'section-compare': ['Section Comparison', 'Compare performance between sections'],
    'student-compare': ['Student Comparison', 'Compare performance between individuals'],
    'rankings':  ['Rankings', 'Performance leaderboard'],
    'predict':   ['Performance Predictor', 'Select subject and student for ML-based forecast'],
  };
  const [title, subtitle] = titles[viewName] || ['EduPulse', ''];
  document.getElementById('page-title').textContent = title;
  document.getElementById('page-subtitle').textContent = subtitle;
  
  // Load subjects when predict view is opened
  if (viewName === 'predict') {
    loadSubjects();
  }
  
  // Load sections when section-compare view is opened
  if (viewName === 'section-compare') {
    loadSectionSelects();
  }
  
  // Load students when student-compare view is opened
  if (viewName === 'student-compare') {
    loadStudentsForComparison();
  }
}

// ── Dashboard ────────────────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const res = await fetch(`${API}/dashboard`);
    const data = await res.json();

    if (!data.total_students || data.total_students === 0) {
      // No students yet
      document.getElementById('kpi-total').textContent = '0';
      document.getElementById('kpi-avg').textContent = '—';
      document.getElementById('kpi-highest').textContent = '—';
      document.getElementById('kpi-pass').textContent = '—';
      return;
    }

    // Update KPIs
    animateCount('kpi-total', data.total_students);
    animateCount('kpi-avg', data.class_average, '%');
    animateCount('kpi-highest', data.highest_score, '%');
    animateCount('kpi-pass', data.pass_rate, '%');

    // Draw charts
    renderGradeChart(data.grade_distribution);
    renderSubjectChart(data.subject_averages);

    // Top 5 students
    renderTopStudents(allStudents.slice(0, 5));

  } catch (err) {
    console.error('Dashboard load error:', err);
  }
}

function animateCount(elementId, target, suffix = '') {
  const el = document.getElementById(elementId);
  if (!el) return;
  const start = 0;
  const duration = 800;
  const startTime = performance.now();

  function update(now) {
    const progress = Math.min((now - startTime) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);  // ease-out cubic
    el.textContent = Math.round(start + (target - start) * eased) + suffix;
    if (progress < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

function renderGradeChart(gradeData) {
  const ctx = document.getElementById('gradeChart').getContext('2d');
  if (gradeChartInstance) gradeChartInstance.destroy();

  const labels = Object.keys(gradeData).filter(k => gradeData[k] > 0);
  const values = labels.map(k => gradeData[k]);
  const colors = labels.map(k => GRADE_COLORS[k] || '#6b7280');

  gradeChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: colors,
        borderColor: '#1e293b',
        borderWidth: 3,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '62%',
      plugins: {
        legend: {
          position: 'right',
          labels: {
            color: '#94a3b8', font: { family: 'DM Sans', size: 12 },
            boxWidth: 12, padding: 10
          }
        },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} students` } }
      }
    }
  });
}

function renderSubjectChart(subjectData) {
  const ctx = document.getElementById('subjectChart').getContext('2d');
  if (subjectChartInstance) subjectChartInstance.destroy();

  const labels = Object.keys(subjectData);
  const values = Object.values(subjectData);

  subjectChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Class Average',
        data: values,
        backgroundColor: 'rgba(99,102,241,0.7)',
        borderColor: '#6366f1',
        borderWidth: 2,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` Avg: ${ctx.raw}%` } }
      },
      scales: {
        x: { ticks: { color: '#94a3b8', font: { family: 'DM Sans' } }, grid: { display: false } },
        y: {
          min: 0, max: 100,
          ticks: { color: '#64748b', font: { family: 'DM Sans' }, callback: v => v + '%' },
          grid: { color: 'rgba(99,102,241,0.08)' }
        }
      }
    }
  });
}

function renderTopStudents(students) {
  const container = document.getElementById('top-students-list');
  if (!students || students.length === 0) {
    container.innerHTML = '<div class="empty-state"><span class="emoji">📚</span><h3>No students yet</h3><p>Click "Load Sample Data" to get started.</p></div>';
    return;
  }

  container.innerHTML = students.map((s, i) => `
    <div class="top-item" onclick="openStudentModal(${s.id})">
      <div class="top-rank">${s.medal || (i+1)}</div>
      <div style="flex:1">
        <div class="top-name">${s.name}</div>
        <div class="top-class">Class ${s.class_name} · ${s.roll_no}</div>
      </div>
      <div class="top-pct">${s.percentage}%</div>
      <div class="top-grade" style="background:${GRADE_COLORS[s.grade]}22;color:${GRADE_COLORS[s.grade]}">${s.grade}</div>
    </div>
  `).join('');
}

// ── Students View ─────────────────────────────────────────────────────────────
async function loadStudents() {
  try {
    const res = await fetch(`${API}/students`);
    const data = await res.json();
    allStudents = data.students || [];
    renderStudentCards(allStudents);
    renderTopStudents(allStudents.slice(0, 5));
    populatePredictDropdown(); // keep predict dropdown in sync
  } catch (err) {
    console.error('Students load error:', err);
    showToast('⚠️ Could not connect to backend. Is Flask running?', 'error');
  }
}

function renderStudentCards(students) {
  const grid = document.getElementById('students-grid');

  if (!students || students.length === 0) {
    grid.innerHTML = `
      <div class="empty-state" style="grid-column:1/-1">
        <span class="emoji">🎒</span>
        <h3>No students found</h3>
        <p>Use "Load Sample Data" or "Add Student" to get started.</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = students.map(s => {
    const pct = s.percentage;
    const color = barColor(pct);
    const trendClass = s.performance_trend?.direction || 'stable';
    const trendIcon = { improving: '↑', declining: '↓', stable: '→', new: '✦' }[trendClass] || '→';

    return `
      <div class="student-card" onclick="openStudentModal(${s.id})">
        <div class="sc-header">
          <div>
            <div class="sc-name">${s.name}</div>
            <div class="sc-roll">${s.roll_no} · Class ${s.class_name}</div>
          </div>
          <div class="sc-grade-badge" style="color:${GRADE_COLORS[s.grade]}">${s.grade}</div>
        </div>

        <div class="sc-bar-label">
          <span>Performance</span>
          <span>${pct}%</span>
        </div>
        <div class="sc-bar">
          <div class="sc-bar-fill" style="width:${pct}%;background:${color}"></div>
        </div>

        <div class="sc-meta">
          <span>🎯 ${s.total}/${s.max_total} marks</span>
          <span class="sc-trend ${trendClass}">${trendIcon} ${trendClass}</span>
          <span>📅 ${s.attendance}% attend.</span>
        </div>

        <div class="sc-actions" onclick="event.stopPropagation()">
          <button class="sc-btn" onclick="openStudentModal(${s.id})">View Report</button>
          <button class="sc-btn" onclick="downloadPDF(${s.id}, '${s.name}')">PDF ↓</button>
          <button class="sc-btn danger" onclick="deleteStudent(${s.id}, '${s.name}')">Delete</button>
        </div>
      </div>
    `;
  }).join('');
}

function filterStudents() {
  const query = document.getElementById('search-input').value.toLowerCase();
  
  // If search is empty, show all students
  if (!query.trim()) {
    renderStudentCards(allStudents);
    return;
  }
  
  // Filter students by name, roll number, or class
  const filtered = allStudents.filter(s =>
    s.name.toLowerCase().includes(query) ||
    s.roll_no.toLowerCase().includes(query) ||
    s.class_name.toLowerCase().includes(query)
  );
  
  // Navigate to Students view and render filtered results
  showView('students');
  renderStudentCards(filtered);
}

// ── Rankings View ─────────────────────────────────────────────────────────────
async function loadRankings() {
  const container = document.getElementById('rankings-table');
  if (!allStudents.length) {
    container.innerHTML = '<div class="empty-state"><span class="emoji">🏆</span><h3>No data yet</h3></div>';
    return;
  }

  const rows = allStudents.map(s => `
    <tr>
      <td><b>${s.medal || s.rank}</b></td>
      <td style="font-weight:600">${s.name}</td>
      <td>${s.roll_no}</td>
      <td>${s.class_name}</td>
      <td>${s.percentage}%</td>
      <td>${s.total}/${s.max_total}</td>
      <td style="color:${GRADE_COLORS[s.grade]};font-weight:700">${s.grade}</td>
      <td>${s.attendance}%</td>
    </tr>
  `).join('');

  container.innerHTML = `
    <table class="rankings-table">
      <thead>
        <tr>
          <th>Rank</th><th>Name</th><th>Roll No.</th>
          <th>Class</th><th>Percentage</th><th>Marks</th>
          <th>Grade</th><th>Attendance</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

// ── Student Detail Modal ──────────────────────────────────────────────────────
async function openStudentModal(studentId) {
  try {
    const res = await fetch(`${API}/students/${studentId}`);
    const s = await res.json();

    const overlay = document.getElementById('modal-overlay');
    const content = document.getElementById('modal-content');

    // Build weak subjects HTML
    const weakHtml = s.weak_subjects.length
      ? s.weak_subjects.map(w => `<div class="weak-chip">⚠️ ${w.subject} (${w.marks})</div>`).join('')
      : '<div style="color:#10b981;font-size:.85rem">✅ No weak subjects — excellent!</div>';

    // Insights list
    const insightHtml = (s.insights || []).map(i => `
      <div class="insight-item">${i}</div>
    `).join('');

    // Subject bars
    const subjectBarsHtml = Object.entries(s.subjects).map(([subj, mark]) => `
      <div class="subject-bar-row">
        <div class="subject-bar-name">${subj}</div>
        <div class="subject-bar-track">
          <div class="subject-bar-fill" style="width:${mark}%;background:${barColor(mark)}"></div>
        </div>
        <div class="subject-bar-val">${mark}</div>
      </div>
    `).join('');

    const trend = s.performance_trend || {};
    const comparison = s.class_comparison || {};

    content.innerHTML = `
      <div class="modal-header">
        <div class="modal-name">${s.name}</div>
        <div class="modal-meta">Roll No: ${s.roll_no} · Class ${s.class_name} · Attendance: ${s.attendance}%</div>
        <div class="modal-grade-row">
          <div class="modal-grade-big" style="color:${GRADE_COLORS[s.grade]}">${s.grade}</div>
          <div class="modal-stats-row">
            <div class="modal-stat">
              <label>Percentage</label>
              <span style="color:${GRADE_COLORS[s.grade]}">${s.percentage}%</span>
            </div>
            <div class="modal-stat">
              <label>Total Marks</label>
              <span>${s.total} / ${s.max_total}</span>
            </div>
            <div class="modal-stat">
              <label>Average</label>
              <span>${s.average}</span>
            </div>
            <div class="modal-stat">
              <label>Rank</label>
              <span>#${allStudents.find(st => st.id === s.id)?.rank || '?'}</span>
            </div>
            <div class="modal-stat">
              <label>vs Class</label>
              <span style="font-size:.9rem;color:${comparison.difference >= 0 ? '#10b981' : '#f43f5e'}">${comparison.position}</span>
            </div>
            <div class="modal-stat">
              <label>Trend</label>
              <span style="font-size:.9rem">${trend.icon || ''} ${trend.direction || 'N/A'}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Subject chart canvas -->
      <div class="modal-section">
        <h4>Subject Performance</h4>
        <div class="modal-chart-wrap">
          <canvas id="modal-chart"></canvas>
        </div>
      </div>

      <div class="modal-section">
        <h4>Marks Breakdown</h4>
        <div class="subject-bars">${subjectBarsHtml}</div>
      </div>

      <div class="modal-section">
        <h4>Weak Subjects</h4>
        <div class="weak-chips">${weakHtml}</div>
      </div>

      <div class="modal-section">
        <h4>Insights</h4>
        <div class="insights-list">${insightHtml}</div>
      </div>

      <div class="modal-actions">
        <button class="modal-btn primary" onclick="viewExamHistory(${s.id}, '${s.name}')">📊 View Previous Exams</button>
        <button class="modal-btn primary" onclick="openAddExamModalFromStudent(${s.id}, '${s.name}')">➕ Add New Exam</button>
        <button class="modal-btn" onclick="downloadPDF(${s.id}, '${s.name}')">⬇ Export PDF</button>
        <button class="modal-btn danger" onclick="deleteStudent(${s.id}, '${s.name}'); closeModal()">🗑 Delete</button>
        <button class="modal-btn" onclick="closeModal()">Close</button>
      </div>
    `;

    overlay.classList.add('open');

    // Render modal bar chart after DOM insert
    setTimeout(() => renderModalChart(s.subjects), 50);

  } catch (err) {
    console.error('Modal error:', err);
    showToast('Failed to load student details', 'error');
  }
}

function renderModalChart(subjects) {
  const ctx = document.getElementById('modal-chart');
  if (!ctx) return;
  if (modalChartInstance) modalChartInstance.destroy();

  const labels = Object.keys(subjects);
  const values = Object.values(subjects);

  modalChartInstance = new Chart(ctx.getContext('2d'), {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: values.map(v => barColor(v) + 'cc'),
        borderColor: values.map(v => barColor(v)),
        borderWidth: 2,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.raw} / 100` } }
      },
      scales: {
        x: { ticks: { color: '#94a3b8', font: { family: 'DM Sans', size: 11 } }, grid: { display: false } },
        y: {
          min: 0, max: 100,
          ticks: { color: '#64748b', font: { family: 'DM Sans', size: 11 } },
          grid: { color: 'rgba(99,102,241,0.08)' }
        }
      }
    }
  });
}

function closeModal(event) {
  if (event && event.target !== document.getElementById('modal-overlay')) return;
  document.getElementById('modal-overlay').classList.remove('open');
  if (modalChartInstance) { modalChartInstance.destroy(); modalChartInstance = null; }
}

// ── View Exam History Modal ───────────────────────────────────────────────────
async function viewExamHistory(studentId, studentName) {
  try {
    const res = await fetch(`${API}/students/${studentId}/exams`);
    const records = await res.json();

    const overlay = document.getElementById('modal-overlay');
    const content = document.getElementById('modal-content');

    if (!records.length) {
      content.innerHTML = `
        <div class="modal-header">
          <div class="modal-name">📋 ${studentName} — Exam History</div>
        </div>
        <div class="empty-state" style="padding:2rem 0">
          <span class="emoji" style="font-size:2.5rem">📝</span>
          <h3>No exam records yet</h3>
          <p>Click "Add New Exam" to start adding exam marks.</p>
        </div>
        <div class="modal-actions">
          <button class="modal-btn primary" onclick="openAddExamModalFromStudent(${studentId}, '${studentName}')">➕ Add New Exam</button>
          <button class="modal-btn" onclick="closeModal()">Back</button>
        </div>
      `;
      return;
    }

    const rows = records.map((r, idx) => `
      <div class="exam-history-card">
        <div class="exam-card-header">
          <span class="exam-badge">Exam ${r.exam_number}</span>
          <span class="exam-label">${r.exam_label}</span>
          <span class="exam-date">${r.recorded_at}</span>
        </div>
        <div class="exam-card-content">
          <div class="exam-percentage" style="color:${barColor(r.percentage)}">
            <strong>${r.percentage}%</strong>
          </div>
          <div class="exam-subjects">
            ${Object.entries(r.subjects).map(([subj, mark]) => `
              <div class="exam-subject-item">
                <span>${subj}</span>
                <span style="color:${barColor(mark)};font-weight:700">${mark}</span>
              </div>
            `).join('')}
          </div>
        </div>
        <div class="exam-actions">
          <button class="exam-delete-btn" onclick="deleteExamFromHistory(${studentId}, ${r.id})">Delete</button>
        </div>
      </div>
    `).join('');

    content.innerHTML = `
      <div class="modal-header">
        <div class="modal-name">📋 ${studentName} — Exam History</div>
        <div class="modal-meta">${records.length} exam${records.length !== 1 ? 's' : ''} recorded</div>
      </div>
      <div class="exam-history-container">
        ${rows}
      </div>
      <div class="modal-actions">
        <button class="modal-btn primary" onclick="openAddExamModalFromStudent(${studentId}, '${studentName}')">➕ Add New Exam</button>
        <button class="modal-btn" onclick="closeModal()">Back</button>
      </div>
    `;
  } catch (err) {
    console.error('Exam history error:', err);
    showToast('Failed to load exam history.', 'error');
  }
}

async function deleteExamFromHistory(studentId, recordId) {
  if (!confirm('Delete this exam record?')) return;
  try {
    await fetch(`${API}/students/${studentId}/exams/${recordId}`, { method: 'DELETE' });
    showToast('Exam record deleted.');
    // Reload the modal
    const student = allStudents.find(s => s.id === studentId);
    if (student) viewExamHistory(studentId, student.name);
  } catch (err) {
    showToast('Failed to delete exam.', 'error');
  }
}

// ── Add Exam from Student Modal ───────────────────────────────────────────────
async function openAddExamModalFromStudent(studentId, studentName) {
  const student = allStudents.find(s => s.id === studentId);
  const overlay = document.getElementById('modal-overlay');
  const content = document.getElementById('modal-content');

  // Get student's latest subject names
  const subjectNames = student ? Object.keys(student.subjects) : ['Math', 'Science', 'English'];

  content.innerHTML = `
    <div class="modal-header">
      <div class="modal-name">➕ Add New Exam — ${studentName}</div>
    </div>
    <div class="add-exam-modal-form">
      <div class="form-group">
        <label>Exam Name</label>
        <input type="text" id="new-exam-label" placeholder="e.g. Unit Test 1, Mid-Term, Final Exam" />
      </div>
      <div class="form-group">
        <label>Subject Marks</label>
        <div id="new-exam-subjects">
          ${subjectNames.map((subj, idx) => `
            <div class="exam-input-row">
              <input type="text" value="${subj}" placeholder="Subject" class="exam-subject-input" disabled />
              <input type="number" min="0" max="100" placeholder="Marks" class="exam-marks-input" />
            </div>
          `).join('')}
        </div>
      </div>
      <div class="modal-actions">
        <button class="modal-btn primary" onclick="submitNewExamFromModal(${studentId}, '${studentName}')">✓ Save Exam</button>
        <button class="modal-btn" onclick="viewExamHistory(${studentId}, '${studentName}')">Back</button>
      </div>
    </div>
  `;
}

async function submitNewExamFromModal(studentId, studentName) {
  const label = document.getElementById('new-exam-label').value.trim() || 'Exam';
  const rows = document.querySelectorAll('.exam-input-row');
  const subjects = {};

  rows.forEach(row => {
    const inputs = row.querySelectorAll('input');
    const subj = inputs[0].value.trim();
    const mark = parseInt(inputs[1].value);
    if (subj && !isNaN(mark)) subjects[subj] = mark;
  });

  if (Object.keys(subjects).length === 0) {
    showToast('⚠️ Please enter at least one subject mark.', 'error');
    return;
  }

  try {
    const res = await fetch(`${API}/students/${studentId}/exams`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ exam_label: label, subjects })
    });
    const data = await res.json();
    showToast(`✅ ${data.message}`);
    await refreshAll();
    // Show exam history after adding
    viewExamHistory(studentId, studentName);
  } catch (err) {
    showToast('❌ Failed to save exam record.', 'error');
  }
}

// ── Add Student Form ──────────────────────────────────────────────────────────
const DEFAULT_SUBJECTS = ['Operating System'];  // Only one subject by default for university system

function initSubjectRows() {
  const container = document.getElementById('subjects-container');
  container.innerHTML = '';
  DEFAULT_SUBJECTS.forEach(s => addSubjectRow(s));
}

function addSubjectRow(name = '') {
  const container = document.getElementById('subjects-container');
  const row = document.createElement('div');
  row.className = 'subject-row';
  row.innerHTML = `
    <input type="text" placeholder="Subject name" value="${name}" oninput="updatePreview()" />
    <input type="number" placeholder="Marks" min="0" max="100" oninput="updatePreview()" />
    <button class="remove-subject-btn" onclick="this.parentElement.remove(); updatePreview()">✕</button>
  `;
  container.appendChild(row);
}

function getSubjectsFromForm() {
  const rows = document.querySelectorAll('.subject-row');
  const subjects = {};
  rows.forEach(row => {
    const inputs = row.querySelectorAll('input');
    const subj = inputs[0].value.trim();
    const mark = parseInt(inputs[1].value);
    if (subj && !isNaN(mark)) subjects[subj] = mark;
  });
  return subjects;
}

function updatePreview() {
  const subjects = getSubjectsFromForm();
  const previewBox = document.getElementById('preview-box');
  const previewContent = document.getElementById('preview-content');

  if (Object.keys(subjects).length === 0) {
    previewBox.style.display = 'none';
    return;
  }

  const marks = Object.values(subjects);
  const total = marks.reduce((a, b) => a + b, 0);
  const max = marks.length * 100;
  const pct = max > 0 ? Math.round((total / max) * 100) : 0;

  // Simple grade calculation in JS
  let grade = 'F';
  if (pct >= 90) grade = 'A+';
  else if (pct >= 80) grade = 'A';
  else if (pct >= 70) grade = 'B';
  else if (pct >= 60) grade = 'C';
  else if (pct >= 33) grade = 'D';

  previewContent.innerHTML = `
    <div class="preview-stat"><span>Total</span><span>${total}/${max}</span></div>
    <div class="preview-stat"><span>Average</span><span>${Math.round(total/marks.length)}</span></div>
    <div class="preview-stat"><span>Percentage</span><span>${pct}%</span></div>
    <div class="preview-stat"><span>Grade</span><span style="color:${GRADE_COLORS[grade]}">${grade}</span></div>
  `;
  previewBox.style.display = 'block';
}

async function submitStudent() {
  const name = document.getElementById('f-name').value.trim();
  const roll = document.getElementById('f-roll').value.trim();
  const cls  = document.getElementById('f-class').value.trim();
  const section = document.getElementById('f-section').value.trim();
  const att  = parseFloat(document.getElementById('f-attendance').value);
  const prev = parseFloat(document.getElementById('f-prev-pct').value) || null;
  const subjects = getSubjectsFromForm();
  const msgEl = document.getElementById('form-message');

  // Validation
  if (!name || !roll || !cls || !section || isNaN(att)) {
    showFormMessage('Please fill in all required fields.', 'error');
    return;
  }
  if (Object.keys(subjects).length === 0) {
    showFormMessage('Please add at least one subject.', 'error');
    return;
  }

  try {
    const res = await fetch(`${API}/students`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name, roll_no: roll, class_name: cls, section,
        attendance: att, previous_percentage: prev, subjects
      })
    });

    const data = await res.json();

    if (res.ok) {
      showFormMessage(`✅ ${name} added! Grade: ${data.grade} (${data.percentage}%)`, 'success');
      showToast(`✅ ${name} added successfully!`);
      resetForm();
      await refreshAll();
      setTimeout(() => showView('students'), 1500);
    } else {
      showFormMessage(`❌ ${data.error}`, 'error');
    }
  } catch (err) {
    showFormMessage('❌ Could not connect to backend. Make sure Flask is running.', 'error');
  }
}

function showFormMessage(text, type) {
  const el = document.getElementById('form-message');
  el.textContent = text;
  el.className = `form-message ${type}`;
  el.style.display = 'block';
}

function resetForm() {
  ['f-name', 'f-roll', 'f-class', 'f-section', 'f-attendance', 'f-prev-pct'].forEach(id => {
    const el = document.getElementById(id);
    if (el.tagName === 'SELECT') {
      el.value = el.options[0].value;
    } else {
      el.value = '';
    }
  });
  initSubjectRows();
  document.getElementById('preview-box').style.display = 'none';
}

// ── Delete Student ────────────────────────────────────────────────────────────
async function deleteStudent(id, name) {
  if (!confirm(`Delete ${name}'s record? This cannot be undone.`)) return;

  try {
    await fetch(`${API}/students/${id}`, { method: 'DELETE' });
    showToast(`🗑 ${name} deleted.`);
    await refreshAll();
  } catch (err) {
    showToast('Failed to delete student.', 'error');
  }
}

// ── PDF Export ────────────────────────────────────────────────────────────────
function downloadPDF(id, name) {
  showToast(`📄 Generating PDF for ${name}…`);
  // Opens the PDF endpoint directly — browser triggers download
  window.open(`${API}/students/${id}/pdf`, '_blank');
}

// ── SECTION COMPARISON VIEW ───────────────────────────────────────────────────
let comparisonChartInstance = null;
let comparisonSubjectChartInstance = null;

// ── STUDENT COMPARISON VIEW ───────────────────────────────────────────────────
let studentCompareChartInstance = null;
let studentCompareDiffChartInstance = null;

async function loadSectionSelects() {
  try {
    const res = await fetch(`${API}/sections`);
    const data = await res.json();
    
    const sel1 = document.getElementById('section1-select');
    const sel2 = document.getElementById('section2-select');
    
    sel1.innerHTML = '<option value="">— Choose Section —</option>';
    sel2.innerHTML = '<option value="">— Choose Section —</option>';
    
    data.sections.forEach(section => {
      const opt1 = document.createElement('option');
      opt1.value = section;
      opt1.textContent = `Section ${section}`;
      sel1.appendChild(opt1);
      
      const opt2 = document.createElement('option');
      opt2.value = section;
      opt2.textContent = `Section ${section}`;
      sel2.appendChild(opt2);
    });
    
    // Set default selections
    if (data.sections.length >= 2) {
      sel1.value = data.sections[0];
      sel2.value = data.sections[1];
    }
  } catch (err) {
    console.error('Error loading sections:', err);
    showToast('⚠️ Could not load sections', 'error');
  }
}

async function loadSectionComparison() {
  const section1 = document.getElementById('section1-select').value;
  const section2 = document.getElementById('section2-select').value;
  const msgEl = document.getElementById('comparison-message');
  
  if (!section1 || !section2) {
    msgEl.textContent = '⚠️ Please select both sections';
    msgEl.className = 'form-message error';
    return;
  }
  
  if (section1 === section2) {
    msgEl.textContent = '⚠️ Please select different sections';
    msgEl.className = 'form-message error';
    return;
  }
  
  msgEl.textContent = '';
  msgEl.className = '';
  
  try {
    const res = await fetch(`${API}/sections/compare?section1=${section1}&section2=${section2}`);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error);
    }
    
    const data = await res.json();
    renderComparisonResults(data);
    
  } catch (err) {
    console.error('Error comparing sections:', err);
    msgEl.textContent = `⚠️ Error: ${err.message}`;
    msgEl.className = 'form-message error';
  }
}

function renderComparisonResults(data) {
  const s1 = data.stats_section1;
  const s2 = data.stats_section2;
  const diff = data.difference;
  
  // Update headers
  document.getElementById('comp-s1-header').textContent = `Section ${data.section1}`;
  document.getElementById('comp-s2-header').textContent = `Section ${data.section2}`;
  
  // Update KPI cards
  document.getElementById('comp-total-s1').textContent = s1.total_students;
  document.getElementById('comp-total-s2').textContent = s2.total_students;
  
  document.getElementById('comp-avg-s1').textContent = s1.average_percentage + '%';
  document.getElementById('comp-avg-s2').textContent = s2.average_percentage + '%';
  
  const avgDiffEl = document.getElementById('comp-avg-diff');
  avgDiffEl.textContent = (diff.average_percentage > 0 ? '+' : '') + diff.average_percentage + '%';
  avgDiffEl.className = 'kpi-diff ' + (diff.average_percentage > 0 ? 'positive' : diff.average_percentage < 0 ? 'negative' : 'neutral');
  
  document.getElementById('comp-high-s1').textContent = s1.highest_score + '%';
  document.getElementById('comp-high-s2').textContent = s2.highest_score + '%';
  
  document.getElementById('comp-attend-s1').textContent = s1.average_attendance + '%';
  document.getElementById('comp-attend-s2').textContent = s2.average_attendance + '%';
  
  document.getElementById('comp-pass-s1').textContent = s1.pass_rate + '%';
  document.getElementById('comp-pass-s2').textContent = s2.pass_rate + '%';
  
  // Update table
  document.getElementById('comp-table-avg-s1').textContent = s1.average_percentage + '%';
  document.getElementById('comp-table-avg-s2').textContent = s2.average_percentage + '%';
  updateDiffCell('comp-table-avg-diff', diff.average_percentage);
  
  document.getElementById('comp-table-attend-s1').textContent = s1.average_attendance + '%';
  document.getElementById('comp-table-attend-s2').textContent = s2.average_attendance + '%';
  updateDiffCell('comp-table-attend-diff', diff.average_attendance);
  
  document.getElementById('comp-table-pass-s1').textContent = s1.pass_rate + '%';
  document.getElementById('comp-table-pass-s2').textContent = s2.pass_rate + '%';
  updateDiffCell('comp-table-pass-diff', diff.pass_rate);
  
  document.getElementById('comp-table-high-s1').textContent = s1.highest_score + '%';
  document.getElementById('comp-table-high-s2').textContent = s2.highest_score + '%';
  updateDiffCell('comp-table-high-diff', s1.highest_score - s2.highest_score);
  
  document.getElementById('comp-table-low-s1').textContent = s1.lowest_score + '%';
  document.getElementById('comp-table-low-s2').textContent = s2.lowest_score + '%';
  updateDiffCell('comp-table-low-diff', s1.lowest_score - s2.lowest_score);
  
  // Render charts
  renderComparisonGradeChart(s1.grade_distribution, s2.grade_distribution, data.section1, data.section2);
  renderComparisonSubjectChart(s1.subject_averages, s2.subject_averages, data.section1, data.section2);
  
  // Show results
  document.getElementById('comparison-results').style.display = 'block';
}

function updateDiffCell(cellId, value) {
  const cell = document.getElementById(cellId);
  const sign = value > 0 ? '+' : '';
  cell.textContent = sign + value.toFixed(1);
  cell.className = 'diff-cell ' + (value > 0 ? 'positive' : value < 0 ? 'negative' : 'neutral');
}

function renderComparisonGradeChart(g1, g2, s1Label, s2Label) {
  const ctx = document.getElementById('comparisonGradeChart').getContext('2d');
  if (comparisonChartInstance) comparisonChartInstance.destroy();
  
  const grades = ['A+', 'A', 'B', 'C', 'D', 'F'];
  const values1 = grades.map(g => g1[g] || 0);
  const values2 = grades.map(g => g2[g] || 0);
  
  comparisonChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: grades,
      datasets: [
        {
          label: `Section ${s1Label}`,
          data: values1,
          backgroundColor: 'rgba(99,102,241,0.7)',
          borderColor: '#6366f1',
          borderWidth: 1
        },
        {
          label: `Section ${s2Label}`,
          data: values2,
          backgroundColor: 'rgba(16,185,129,0.7)',
          borderColor: '#10b981',
          borderWidth: 1
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', font: { family: 'DM Sans', size: 12 }, padding: 15 }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(99,102,241,0.1)' }
        },
        x: {
          ticks: { color: '#94a3b8' },
          grid: { display: false }
        }
      }
    }
  });
}

function renderComparisonSubjectChart(subj1, subj2, s1Label, s2Label) {
  const ctx = document.getElementById('comparisonSubjectChart').getContext('2d');
  if (comparisonSubjectChartInstance) comparisonSubjectChartInstance.destroy();
  
  const subjects = Object.keys({ ...subj1, ...subj2 });
  const values1 = subjects.map(s => subj1[s] || 0);
  const values2 = subjects.map(s => subj2[s] || 0);
  
  comparisonSubjectChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: subjects,
      datasets: [
        {
          label: `Section ${s1Label}`,
          data: values1,
          backgroundColor: 'rgba(99,102,241,0.7)',
          borderColor: '#6366f1',
          borderWidth: 1
        },
        {
          label: `Section ${s2Label}`,
          data: values2,
          backgroundColor: 'rgba(16,185,129,0.7)',
          borderColor: '#10b981',
          borderWidth: 1
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', font: { family: 'DM Sans', size: 12 }, padding: 15 }
        }
      },
      scales: {
        x: {
          beginAtZero: true,
          max: 100,
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(99,102,241,0.1)' }
        },
        y: {
          ticks: { color: '#94a3b8' },
          grid: { display: false }
        }
      }
    }
  });
}

// ── Student Comparison ─────────────────────────────────────────────────────────

async function loadStudentsForComparison() {
  try {
    const res = await fetch(`${API}/students`);
    if (!res.ok) throw new Error('Failed to load students');
    
    const data = await res.json();
    const students = data.students || [];
    
    // Populate student 1 dropdown
    const select1 = document.getElementById('student1-select');
    select1.innerHTML = '<option value="">— Choose Student —</option>';
    students.forEach(s => {
      const option = document.createElement('option');
      option.value = s.id;
      option.textContent = `${s.name} (${s.roll_no}) - ${s.section}`;
      select1.appendChild(option);
    });
    
    // Populate student 2 dropdown
    const select2 = document.getElementById('student2-select');
    select2.innerHTML = '<option value="">— Choose Student —</option>';
    students.forEach(s => {
      const option = document.createElement('option');
      option.value = s.id;
      option.textContent = `${s.name} (${s.roll_no}) - ${s.section}`;
      select2.appendChild(option);
    });
    
  } catch (err) {
    console.error('Error loading students:', err);
  }
}

async function loadStudentComparison() {
  const student1 = document.getElementById('student1-select').value;
  const student2 = document.getElementById('student2-select').value;
  const msgEl = document.getElementById('student-comparison-message');
  
  if (!student1 || !student2) {
    msgEl.textContent = '⚠️ Please select both students';
    msgEl.className = 'form-message error';
    return;
  }
  
  if (student1 === student2) {
    msgEl.textContent = '⚠️ Please select different students';
    msgEl.className = 'form-message error';
    return;
  }
  
  msgEl.textContent = '';
  msgEl.className = '';
  
  try {
    const res = await fetch(`${API}/students/compare?student1=${student1}&student2=${student2}`);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error);
    }
    
    const data = await res.json();
    renderStudentComparisonResults(data);
    
  } catch (err) {
    console.error('Error comparing students:', err);
    msgEl.textContent = `⚠️ Error: ${err.message}`;
    msgEl.className = 'form-message error';
  }
}

function renderStudentComparisonResults(data) {
  const s1 = data.student1;
  const s2 = data.student2;
  const diff = data.difference;
  
  // Update KPI cards
  const pctDiff = document.getElementById('s-comp-pct-diff');
  pctDiff.textContent = (diff.percentage > 0 ? '+' : '') + diff.percentage.toFixed(1) + '%';
  pctDiff.className = 'kpi-diff ' + (diff.percentage > 0 ? 'positive' : diff.percentage < 0 ? 'negative' : 'neutral');
  
  document.getElementById('s-comp-pct-s1').textContent = s1.percentage.toFixed(1) + '%';
  document.getElementById('s-comp-pct-s2').textContent = s2.percentage.toFixed(1) + '%';
  
  document.getElementById('s-comp-grade-s1').textContent = s1.grade;
  document.getElementById('s-comp-grade-s2').textContent = s2.grade;
  
  document.getElementById('s-comp-attend-s1').textContent = s1.attendance.toFixed(1) + '%';
  document.getElementById('s-comp-attend-s2').textContent = s2.attendance.toFixed(1) + '%';
  
  document.getElementById('s-comp-prev-s1').textContent = s1.previous_percentage + '%';
  document.getElementById('s-comp-prev-s2').textContent = s2.previous_percentage + '%';
  
  // Update student info
  document.getElementById('s-comp-name-s1').textContent = s1.name;
  document.getElementById('s-comp-name-s2').textContent = s2.name;
  
  document.getElementById('s-comp-roll-s1').textContent = s1.roll_no;
  document.getElementById('s-comp-roll-s2').textContent = s2.roll_no;
  
  document.getElementById('s-comp-section-s1').textContent = s1.section;
  document.getElementById('s-comp-section-s2').textContent = s2.section;
  
  document.getElementById('s-comp-table-name-s1').textContent = s1.name;
  document.getElementById('s-comp-table-name-s2').textContent = s2.name;
  
  // Subject marks
  const subj1Div = document.getElementById('s-comp-subjects-s1');
  const subj2Div = document.getElementById('s-comp-subjects-s2');
  
  subj1Div.innerHTML = Object.entries(s1.subjects)
    .map(([subj, mark]) => `<div><strong>${subj}:</strong> ${mark}</div>`)
    .join('');
  
  subj2Div.innerHTML = Object.entries(s2.subjects)
    .map(([subj, mark]) => `<div><strong>${subj}:</strong> ${mark}</div>`)
    .join('');
  
  // Subject comparison table
  const tbody = document.getElementById('student-subject-comparison-body');
  tbody.innerHTML = '';
  
  for (const subj in diff.subjects) {
    const row = document.createElement('tr');
    const subjDiff = diff.subjects[subj];
    const mark1 = s1.subjects[subj] || 0;
    const mark2 = s2.subjects[subj] || 0;
    
    row.innerHTML = `
      <td>${subj}</td>
      <td>${mark1}</td>
      <td>${mark2}</td>
      <td class="diff-cell ${subjDiff.direction === 'higher' ? 'positive' : subjDiff.direction === 'lower' ? 'negative' : 'neutral'}">
        ${subjDiff.direction === 'higher' ? '+' : ''}${subjDiff.difference}
      </td>
    `;
    tbody.appendChild(row);
  }
  
  // Render charts
  renderStudentComparisonCharts(s1, s2, diff);
  
  // Show results
  document.getElementById('student-comparison-results').style.display = 'block';
}

function renderStudentComparisonCharts(s1, s2, diff) {
  // Subject marks comparison chart
  const ctx1 = document.getElementById('student-compare-chart').getContext('2d');
  if (studentCompareChartInstance) studentCompareChartInstance.destroy();
  
  const subjects = Object.keys(s1.subjects);
  const values1 = subjects.map(s => s1.subjects[s] || 0);
  const values2 = subjects.map(s => s2.subjects[s] || 0);
  
  studentCompareChartInstance = new Chart(ctx1, {
    type: 'bar',
    data: {
      labels: subjects,
      datasets: [
        {
          label: s1.name,
          data: values1,
          backgroundColor: 'rgba(99,102,241,0.7)',
          borderColor: '#6366f1',
          borderWidth: 1
        },
        {
          label: s2.name,
          data: values2,
          backgroundColor: 'rgba(16,185,129,0.7)',
          borderColor: '#10b981',
          borderWidth: 1
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', font: { family: 'DM Sans', size: 12 }, padding: 15 }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(99,102,241,0.1)' }
        },
        x: {
          ticks: { color: '#94a3b8' },
          grid: { display: false }
        }
      }
    }
  });
  
  // Subject difference chart
  const ctx2 = document.getElementById('student-compare-diff-chart').getContext('2d');
  if (studentCompareDiffChartInstance) studentCompareDiffChartInstance.destroy();
  
  const diffValues = subjects.map(s => diff.subjects[s]?.difference || 0);
  const diffColors = diffValues.map(v => v > 0 ? 'rgba(99,102,241,0.7)' : v < 0 ? 'rgba(239,68,68,0.7)' : 'rgba(156,163,175,0.7)');
  
  studentCompareDiffChartInstance = new Chart(ctx2, {
    type: 'bar',
    data: {
      labels: subjects,
      datasets: [
        {
          label: `${s1.name} vs ${s2.name}`,
          data: diffValues,
          backgroundColor: diffColors,
          borderColor: diffValues.map((_, i) => 
            diffColors[i].includes('99,102') ? '#6366f1' : 
            diffColors[i].includes('239,68') ? '#ef4444' : '#9ca3af'
          ),
          borderWidth: 1
        }
      ]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', font: { family: 'DM Sans', size: 12 }, padding: 15 }
        }
      },
      scales: {
        x: {
          beginAtZero: true,
          ticks: { color: '#94a3b8' },
          grid: { color: 'rgba(99,102,241,0.1)' }
        },
        y: {
          ticks: { color: '#94a3b8' },
          grid: { display: false }
        }
      }
    }
  });
}

// ── Seed Database ─────────────────────────────────────────────────────────────
async function seedDatabase() {
  showToast('⏳ Loading sample data…');
  try {
    const res = await fetch(`${API}/seed`, { method: 'POST' });
    const data = await res.json();
    showToast(`✅ ${data.message}`);
    await refreshAll();
    
    // Hide the seed button after successful load
    const seedBtn = document.getElementById('seed-btn');
    if (seedBtn) {
      seedBtn.style.display = 'none';
    }
    
    showView('dashboard');
  } catch (err) {
    showToast('⚠️ Backend not reachable. Run: python app.py', 'error');
  }
}

// ── PREDICTION VIEW ───────────────────────────────────────────────────────────

let predictStudentId = null;
let predictSubjectId = null;
let predictChartInstance = null;
let currentStudentSubjects = []; // subjects from latest exam for the form

// Load all available subjects into the subject dropdown
async function loadSubjects() {
  try {
    const res = await fetch(`${API}/subjects`);
    const data = await res.json();
    const sel = document.getElementById('predict-subject-select');
    sel.innerHTML = '<option value="">— Choose a subject —</option>';
    
    // Add "Overall Prediction" option
    const overallOpt = document.createElement('option');
    overallOpt.value = 'overall';
    overallOpt.textContent = '📊 Overall Prediction (All Subjects)';
    sel.appendChild(overallOpt);
    
    // Add divider
    const divider = document.createElement('option');
    divider.disabled = true;
    divider.textContent = '─────────────────────';
    sel.appendChild(divider);
    
    if (data.subjects && data.subjects.length > 0) {
      // Select first subject by default if available
      const firstSubject = data.subjects[0];
      data.subjects.forEach((subject) => {
        const opt = document.createElement('option');
        opt.value = subject;
        opt.textContent = subject;
        sel.appendChild(opt);
      });
      // Auto-select first subject
      sel.value = firstSubject;
      await loadSubjectStudents();
    }
  } catch (err) {
    console.error('Failed to load subjects:', err);
  }
}

// Called when subject is selected
async function loadSubjectStudents() {
  const subjectSel = document.getElementById('predict-subject-select');
  predictSubjectId = subjectSel.value;
  const studentSel = document.getElementById('predict-student-select');
  
  if (!predictSubjectId) {
    studentSel.innerHTML = '<option value="">— Choose a student —</option>';
    return;
  }

  try {
    let res, data;
    
    // If "overall" is selected, fetch all students
    if (predictSubjectId === 'overall') {
      res = await fetch(`${API}/students`);
      data = await res.json();
      if (Array.isArray(data)) {
        data = { students: data };
      } else if (data.students === undefined) {
        data = { students: [] };
      }
    } else {
      // Fetch students for specific subject
      res = await fetch(`${API}/students/by-subject/${encodeURIComponent(predictSubjectId)}`);
      data = await res.json();
    }
    
    studentSel.innerHTML = '<option value="">— Choose a student —</option>';
    if (data.students && data.students.length > 0) {
      data.students.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s.id;
        const percentage = s.percentage !== undefined ? s.percentage : '—';
        // Format: Name (Roll No) - Percentage%
        opt.textContent = `${s.name} (${s.roll_no}) - ${percentage}%`;
        studentSel.appendChild(opt);
      });
    }
  } catch (err) {
    console.error('Failed to load students by subject:', err);
    showToast('⚠️ Could not load students for this subject', 'error');
  }
}

// Called when student is selected
async function loadPredictStudent() {
  const sel = document.getElementById('predict-student-select');
  predictStudentId = sel.value;

  if (!predictStudentId) {
    document.getElementById('predict-history-card').style.display = 'none';
    document.getElementById('predict-result').style.display = 'none';
    return;
  }

  // Find student's latest subjects to pre-fill exam form
  const student = allStudents.find(s => s.id == predictStudentId);
  if (student) {
    currentStudentSubjects = Object.keys(student.subjects);
    const subjectDisplay = predictSubjectId === 'overall' ? 'All Subjects' : predictSubjectId;
    document.getElementById('predict-student-name').textContent =
      `📋 ${student.name} (${subjectDisplay}) — Exam History`;
  }

  document.getElementById('predict-history-card').style.display = 'block';
  document.getElementById('predict-result').style.display = 'none';
  hideAddExamForm();
  await loadExamHistory();
}

// Legacy function for backward compatibility
function populatePredictDropdown() {
  // Now we populate both subject and student dropdowns
  loadSubjects();
}

async function loadExamHistory() {
  if (!predictStudentId) return;

  try {
    // Build URL with subject filter if a specific subject is selected
    let url = `${API}/students/${predictStudentId}/exams`;
    if (predictSubjectId && predictSubjectId !== 'overall') {
      url += `?subject=${encodeURIComponent(predictSubjectId)}`;
    }
    
    const res = await fetch(url);
    const records = await res.json();
    renderExamHistoryTable(records, predictSubjectId);

    // Show "Run Prediction" button only if at least 1 record exists
    const btn = document.getElementById('predict-run-btn');
    btn.style.display = records.length >= 1 ? 'block' : 'none';
    if (records.length === 0) {
      btn.textContent = '+ Add at least 1 exam record to predict';
      btn.style.opacity = '0.5';
      btn.onclick = null;
    } else {
      btn.textContent = '🔮 Run Prediction →';
      btn.style.opacity = '1';
      btn.onclick = runPrediction;
    }
  } catch (err) {
    console.error('Exam history load error:', err);
  }
}

function renderExamHistoryTable(records, selectedSubject) {
  const container = document.getElementById('exam-history-table');

  if (!records.length) {
    container.innerHTML = `
      <div class="empty-state" style="padding:1.5rem 0">
        <span class="emoji" style="font-size:2rem">📝</span>
        <h3>No exam records yet</h3>
        <p>Click "+ Add Exam Record" to enter past marks.</p>
      </div>
    `;
    return;
  }

  const rows = records.map(r => {
    const subjectDisplay = r.subject_name || 'N/A';
    return `
      <tr>
        <td><b>${r.exam_number}</b></td>
        <td>${r.exam_label}</td>
        <td>${subjectDisplay}</td>
        <td style="color:${barColor(r.percentage)};font-weight:700">${r.percentage}%</td>
        <td>
          <button class="del-exam-btn" onclick="deleteExamRecord(${r.id})" title="Delete">✕</button>
        </td>
      </tr>
    `;
  }).join('');

  const subjectColumnLabel = (selectedSubject && selectedSubject !== 'overall') 
    ? selectedSubject 
    : 'Subject';
  const percentageLabel = (selectedSubject && selectedSubject !== 'overall') 
    ? `${selectedSubject} %` 
    : 'Overall %';

  container.innerHTML = `
    <table class="exam-history-table">
      <thead>
        <tr>
          <th>#</th><th>Exam</th><th>${subjectColumnLabel}</th><th>${percentageLabel}</th><th></th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

function showAddExamForm() {
  const formEl = document.getElementById('add-exam-form');
  formEl.style.display = 'block';

  // Pre-fill subject rows from the student's latest exam subjects
  const container = document.getElementById('ef-subjects-container');
  container.innerHTML = '';

  const subjects = currentStudentSubjects.length
    ? currentStudentSubjects
    : ['Math', 'Science', 'English'];

  subjects.forEach(subj => {
    const row = document.createElement('div');
    row.className = 'ef-subject-row';
    row.innerHTML = `
      <input type="text" value="${subj}" placeholder="Subject" />
      <input type="number" placeholder="Marks" min="0" max="100" />
    `;
    container.appendChild(row);
  });
}

function hideAddExamForm() {
  document.getElementById('add-exam-form').style.display = 'none';
}

async function submitExamRecord() {
  const label = document.getElementById('ef-label').value.trim() || `Exam`;
  const rows = document.querySelectorAll('.ef-subject-row');
  const subjects = {};

  rows.forEach(row => {
    const inputs = row.querySelectorAll('input');
    const subj = inputs[0].value.trim();
    const mark = parseInt(inputs[1].value);
    if (subj && !isNaN(mark)) subjects[subj] = mark;
  });

  if (Object.keys(subjects).length === 0) {
    showToast('⚠️ Please enter at least one subject mark.');
    return;
  }

  try {
    const res = await fetch(`${API}/students/${predictStudentId}/exams`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ exam_label: label, subjects })
    });
    const data = await res.json();
    showToast(`✅ ${data.message} — ${data.percentage}% (${data.grade})`);
    hideAddExamForm();
    document.getElementById('ef-label').value = '';
    await loadExamHistory();
  } catch (err) {
    showToast('❌ Failed to save exam record.', 'error');
  }
}

async function deleteExamRecord(recordId) {
  if (!confirm('Delete this exam record?')) return;
  try {
    await fetch(`${API}/students/${predictStudentId}/exams/${recordId}`, { method: 'DELETE' });
    showToast('Exam record deleted.');
    await loadExamHistory();
    // Hide result if records changed
    document.getElementById('predict-result').style.display = 'none';
  } catch (err) {
    showToast('Failed to delete.', 'error');
  }
}

async function runPrediction() {
  if (!predictStudentId) return;
  showToast('⏳ Running Polynomial Regression…');

  try {
    // Build URL with subject parameter if not "overall"
    let url = `${API}/students/${predictStudentId}/predict`;
    if (predictSubjectId && predictSubjectId !== 'overall') {
      url += `?subject=${encodeURIComponent(predictSubjectId)}`;
    }
    
    const res = await fetch(url);
    const pred = await res.json();
    renderPredictionResult(pred);
    document.getElementById('predict-result').style.display = 'block';
    // Smooth scroll to results
    document.getElementById('predict-result').scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (err) {
    showToast('❌ Prediction failed — check Flask is running.', 'error');
  }
}

function renderPredictionResult(pred) {
  if (!pred.has_prediction) {
    showToast(pred.message || 'Not enough data for prediction.');
    return;
  }

  const gradeColor = pred.predicted_grade_color || '#6366f1';

  // Main prediction card
  document.getElementById('pred-pct').textContent = `${pred.predicted_percentage}%`;
  document.getElementById('pred-pct').style.color = gradeColor;
  document.getElementById('pred-grade').textContent = `Grade ${pred.predicted_grade}`;
  document.getElementById('pred-grade').style.color = gradeColor;
  document.getElementById('pred-confidence').textContent = `Confidence: ${pred.confidence}`;

  // Trend + risk card
  const trendEl = document.getElementById('pred-trend');
  trendEl.textContent = pred.trend_label;
  trendEl.style.color = pred.trend_color;
  const riskEl = document.getElementById('pred-risk');
  riskEl.textContent = pred.risk_label;
  riskEl.style.color = pred.risk_color;

  const ngi = pred.next_grade_info;
  document.getElementById('pred-next-grade').textContent =
    ngi?.message || '';

  // Trajectory chart
  renderPredictionChart(pred);

  // Subject predictions
  const subjectContainer = document.getElementById('pred-subject-bars');
  const subjPreds = pred.subject_predictions || {};
  // Get subject marks from the most recent actual exam for comparison
  const student = allStudents.find(s => s.id == predictStudentId);
  const latestSubjects = student?.subjects || {};

  subjectContainer.innerHTML = Object.entries(subjPreds).map(([subj, predicted]) => {
    const latest = latestSubjects[subj] ?? null;
    const arrow = latest === null ? '' : predicted > latest ? '↑' : predicted < latest ? '↓' : '→';
    const arrowColor = predicted > (latest ?? predicted) ? '#10b981'
                     : predicted < (latest ?? predicted) ? '#f43f5e' : '#f59e0b';
    return `
      <div class="pred-subject-bar-row">
        <div class="pred-subject-name">${subj}</div>
        <div class="pred-bar-track">
          <div class="pred-bar-fill" style="width:${predicted}%;background:${barColor(predicted)}"></div>
        </div>
        <div class="pred-bar-val">${predicted.toFixed(0)}</div>
        <div class="pred-bar-arrow" style="color:${arrowColor}">${arrow}</div>
      </div>
    `;
  }).join('');

  // Recommendations
  const recsContainer = document.getElementById('pred-recommendations');
  recsContainer.innerHTML = (pred.recommendations || []).map(r => `
    <div class="insight-item">${r}</div>
  `).join('') || '<div class="insight-item">No recommendations — keep up the good work!</div>';
}

function renderPredictionChart(pred) {
  const ctx = document.getElementById('predict-chart');
  if (!ctx) return;
  if (predictChartInstance) predictChartInstance.destroy();

  const history = pred.history_chart || [];
  const labels  = history.map(h => h.exam);
  const actuals = history.map(h => h.percentage);

  // Add predicted point
  labels.push(`Exam ${pred.next_exam_number} (Predicted)`);
  actuals.push(null);  // null = no actual dot for predicted
  const predictedPoints = history.map(() => null);
  predictedPoints.push(pred.predicted_percentage);

  // Trend line across all points (using polynomial regression from backend)
  const allExamNos = [...history.map(h => h.exam_no), pred.next_exam_number];
  const trendLine = allExamNos.map(n => {
    const val = pred.poly_a * n * n + pred.poly_b * n + pred.poly_c;
    return Math.max(0, Math.min(100, Math.round(val * 100) / 100));
  });

  predictChartInstance = new Chart(ctx.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Actual Score',
          data: actuals,
          borderColor: '#6366f1',
          backgroundColor: 'rgba(99,102,241,0.12)',
          pointBackgroundColor: '#6366f1',
          pointRadius: 6,
          pointHoverRadius: 8,
          borderWidth: 2.5,
          tension: 0.35,
          fill: true,
        },
        {
          label: 'Predicted',
          data: predictedPoints,
          borderColor: pred.trend_color || '#f59e0b',
          backgroundColor: 'transparent',
          pointBackgroundColor: pred.trend_color || '#f59e0b',
          pointRadius: 9,
          pointStyle: 'star',
          borderWidth: 0,
          tension: 0,
        },
        {
          label: 'Trend Line (Regression)',
          data: trendLine,
          borderColor: 'rgba(245,158,11,0.5)',
          borderDash: [6, 4],
          borderWidth: 1.5,
          pointRadius: 0,
          tension: 0,
          fill: false,
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: {
          labels: { color: '#94a3b8', font: { family: 'DM Sans', size: 11 }, boxWidth: 12 }
        },
        tooltip: {
          callbacks: {
            label: ctx => {
              if (ctx.raw === null) return null;
              return ` ${ctx.dataset.label}: ${ctx.raw}%`;
            }
          }
        }
      },
      scales: {
        x: {
          ticks: { color: '#94a3b8', font: { family: 'DM Sans', size: 11 } },
          grid: { color: 'rgba(99,102,241,0.06)' }
        },
        y: {
          min: 0, max: 100,
          ticks: {
            color: '#64748b',
            font: { family: 'DM Sans', size: 11 },
            callback: v => v + '%'
          },
          grid: { color: 'rgba(99,102,241,0.06)' }
        }
      }
    }
  });
}
let toastTimer = null;
function showToast(message) {
  const toast = document.getElementById('toast');
  toast.textContent = message;
  toast.classList.add('show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 3500);
}
