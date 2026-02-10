(() => {
  'use strict';

  // =========================
  // Small helpers
  // =========================
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  const toastHost = () => $('#toastHost');
  function toast(type, title, msg) {
    const host = toastHost();
    if (!host) return;

    const el = document.createElement('div');
    el.className = `toast toast--${type || 'info'}`;
    el.innerHTML = `
      <div class="toast__title">${escapeHtml(title || '')}</div>
      <div class="toast__msg">${escapeHtml(msg || '')}</div>
    `;
    host.appendChild(el);

    setTimeout(() => el.classList.add('is-in'), 10);
    setTimeout(() => {
      el.classList.remove('is-in');
      setTimeout(() => el.remove(), 250);
    }, 3500);
  }

  function escapeHtml(s) {
    return String(s ?? '')
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
      .replaceAll("'", '&#039;');
  }

  // =========================
  // Demo state (no backend)
  // =========================
  const demo = {
    user: { email: 'demo@multicompany.local', role: 'admin' },
    activeCompanyId: 1,
    companies: [
      { id: 1, name: 'Nova Studio' },
      { id: 2, name: 'Pulse Factory' },
    ],
    users: [
      { id: 1, email: 'demo@multicompany.local', role: 'admin' },
      { id: 2, email: 'manager@multicompany.local', role: 'manager' },
      { id: 3, email: 'user@multicompany.local', role: 'user' },
    ],
    projects: [
      { id: 10, company_id: 1, name: 'Site vitrine', description: 'Landing + SEO + perf.' },
      { id: 11, company_id: 1, name: 'App mobile', description: 'Prototype + auth + push.' },
      { id: 20, company_id: 2, name: 'CRM interne', description: 'Pipeline + exports.' },
    ],
    tasks: [
      { id: 100, company_id: 1, project_id: 10, title: 'Maquette homepage', status: 'done', description: '' },
      { id: 101, company_id: 1, project_id: 10, title: 'Intégration hero', status: 'doing', description: '' },
      { id: 102, company_id: 1, project_id: 11, title: 'Écran login', status: 'todo', description: 'UX clean' },
      { id: 200, company_id: 2, project_id: 20, title: 'Export XLSX', status: 'doing', description: '' },
    ],
    notifications: [
      { id: 1, company_id: 1, message: 'Bienvenue sur Nova Studio ✅', created_at: new Date().toISOString(), read: false },
      { id: 2, company_id: 1, message: 'Tâche “Intégration hero” passée en cours.', created_at: new Date().toISOString(), read: true },
    ],
  };

  // =========================
  // UI references
  // =========================
  const viewAuth = $('#viewAuth');
  const viewApp = $('#viewApp');

  const userBadge = $('#userBadge');
  const userEmail = $('#userEmail');
  const btnLogout = $('#btnLogout');

  const activeCompanyBadge = $('#activeCompanyBadge');
  const activeCompanyName = $('#activeCompanyName');

  const pages = $$('[data-page]');
  const navItems = $$('.nav__item');

  // KPI
  const kpiCompanies = $('#kpiCompanies');
  const kpiProjects = $('#kpiProjects');
  const kpiTasks = $('#kpiTasks');
  const recentActivity = $('#recentActivity');

  // Lists
  const companiesList = $('#companiesList');
  const usersList = $('#usersList');
  const projectsList = $('#projectsList');
  const tasksList = $('#tasksList');
  const notificationsList = $('#notificationsList');

  // Forms
  const formCreateCompany = $('#formCreateCompany');
  const companyName = $('#companyName');

  const formUpsertProject = $('#formUpsertProject');
  const projectId = $('#projectId');
  const projectName = $('#projectName');
  const projectDesc = $('#projectDesc');
  const btnProjectReset = $('#btnProjectReset');

  const formUpsertTask = $('#formUpsertTask');
  const taskId = $('#taskId');
  const taskTitle = $('#taskTitle');
  const taskProject = $('#taskProject');
  const taskStatus = $('#taskStatus');
  const taskDesc = $('#taskDesc');
  const btnTaskReset = $('#btnTaskReset');
  const taskProjectFilter = $('#taskProjectFilter');
  const taskStatusFilter = $('#taskStatusFilter');

  // exports
  const btnExportProjects = $('#btnExportProjects');
  const btnExportTasks = $('#btnExportTasks');

  // =========================
  // Router
  // =========================
  function getRoute() {
    const h = (location.hash || '#dashboard').replace('#', '');
    return h || 'dashboard';
  }

  function setRoute(route) {
    location.hash = `#${route}`;
  }

  function showPage(route) {
    pages.forEach((p) => {
      const isTarget = p.dataset.page === route;
      p.classList.toggle('hidden', !isTarget);
      p.setAttribute('aria-hidden', String(!isTarget));
    });

    navItems.forEach((b) => {
      b.classList.toggle('is-active', b.dataset.route === route);
    });
  }

  // =========================
  // Rendering
  // =========================
  function renderTopbar() {
    userBadge?.classList.remove('hidden');
    if (userEmail) userEmail.textContent = demo.user.email;

    activeCompanyBadge?.classList.remove('hidden');
    const c = demo.companies.find((x) => x.id === demo.activeCompanyId);
    if (activeCompanyName) activeCompanyName.textContent = c ? c.name : 'Aucune entreprise';
  }

  function renderDashboard() {
    if (kpiCompanies) kpiCompanies.textContent = String(demo.companies.length);

    const projects = demo.projects.filter((p) => p.company_id === demo.activeCompanyId);
    const tasks = demo.tasks.filter((t) => t.company_id === demo.activeCompanyId);

    if (kpiProjects) kpiProjects.textContent = String(projects.length);
    if (kpiTasks) kpiTasks.textContent = String(tasks.length);

    if (recentActivity) {
      recentActivity.textContent =
        tasks.length === 0
          ? 'Aucune donnée.'
          : `Dernière tâche: “${tasks[0].title}” (${tasks[0].status}).`;
    }
  }

  function renderCompanies() {
    if (!companiesList) return;
    companiesList.innerHTML = '';

    demo.companies.forEach((c) => {
      const row = document.createElement('div');
      row.className = `list__item ${c.id === demo.activeCompanyId ? 'is-selected' : ''}`;
      row.innerHTML = `
        <div class="list__main">
          <div class="list__title">${escapeHtml(c.name)}</div>
          <div class="list__meta muted small">id: ${c.id}</div>
        </div>
        <div class="list__actions">
          <button class="btn btn--secondary btn-sm" data-act="select" data-id="${c.id}">Sélectionner</button>
          <button class="btn btn--ghost btn-sm" data-act="delete" data-id="${c.id}">Supprimer</button>
        </div>
      `;
      companiesList.appendChild(row);
    });

    companiesList.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-act]');
      if (!btn) return;
      const id = Number(btn.dataset.id);
      const act = btn.dataset.act;

      if (act === 'select') {
        demo.activeCompanyId = id;
        renderAll();
        toast('success', 'OK', 'Entreprise active mise à jour.');
      }

      if (act === 'delete') {
        if (demo.companies.length <= 1) {
          toast('error', 'Erreur', "Tu dois garder au moins 1 entreprise en demo.");
          return;
        }
        demo.companies = demo.companies.filter((c) => c.id !== id);
        if (demo.activeCompanyId === id) demo.activeCompanyId = demo.companies[0].id;
        demo.projects = demo.projects.filter((p) => p.company_id !== id);
        demo.tasks = demo.tasks.filter((t) => t.company_id !== id);
        renderAll();
        toast('success', 'Supprimé', 'Entreprise supprimée (demo).');
      }
    }, { once: true });
  }

  function renderUsers() {
    if (!usersList) return;
    usersList.innerHTML = '';

    demo.users.forEach((u) => {
      const row = document.createElement('div');
      row.className = 'list__item';
      row.innerHTML = `
        <div class="list__main">
          <div class="list__title">${escapeHtml(u.email)}</div>
          <div class="list__meta muted small">role: ${escapeHtml(u.role)}</div>
        </div>
        <div class="list__actions">
          <button class="btn btn--ghost btn-sm" disabled>Changer rôle (demo)</button>
        </div>
      `;
      usersList.appendChild(row);
    });
  }

  function renderProjects() {
    if (!projectsList) return;
    projectsList.innerHTML = '';

    const projects = demo.projects.filter((p) => p.company_id === demo.activeCompanyId);

    projects.forEach((p) => {
      const row = document.createElement('div');
      row.className = 'list__item';
      row.innerHTML = `
        <div class="list__main">
          <div class="list__title">${escapeHtml(p.name)}</div>
          <div class="list__meta muted small">${escapeHtml(p.description || '')}</div>
        </div>
        <div class="list__actions">
          <button class="btn btn--secondary btn-sm" data-act="edit" data-id="${p.id}">Éditer</button>
          <button class="btn btn--ghost btn-sm" data-act="delete" data-id="${p.id}">Supprimer</button>
        </div>
      `;
      projectsList.appendChild(row);
    });

    projectsList.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-act]');
      if (!btn) return;

      const id = Number(btn.dataset.id);
      const act = btn.dataset.act;

      if (act === 'edit') {
        const p = demo.projects.find((x) => x.id === id);
        if (!p) return;
        if (projectId) projectId.value = String(p.id);
        if (projectName) projectName.value = p.name;
        if (projectDesc) projectDesc.value = p.description || '';
        toast('info', 'Édition', 'Projet chargé dans le formulaire.');
      }

      if (act === 'delete') {
        demo.projects = demo.projects.filter((x) => x.id !== id);
        demo.tasks = demo.tasks.filter((t) => t.project_id !== id);
        renderAll();
        toast('success', 'Supprimé', 'Projet supprimé (demo).');
      }
    }, { once: true });
  }

  function renderTasks() {
    if (!tasksList) return;

    const activeCompanyTasks = demo.tasks.filter((t) => t.company_id === demo.activeCompanyId);
    const activeProjects = demo.projects.filter((p) => p.company_id === demo.activeCompanyId);

    // fill selects
    const fillProjectSelect = (sel) => {
      if (!sel) return;
      sel.innerHTML = '';
      activeProjects.forEach((p) => {
        const opt = document.createElement('option');
        opt.value = String(p.id);
        opt.textContent = p.name;
        sel.appendChild(opt);
      });
    };
    fillProjectSelect(taskProject);

    // filter select
    if (taskProjectFilter) {
      const current = taskProjectFilter.value;
      taskProjectFilter.innerHTML = `<option value="">Tous les projets</option>`;
      activeProjects.forEach((p) => {
        const opt = document.createElement('option');
        opt.value = String(p.id);
        opt.textContent = p.name;
        taskProjectFilter.appendChild(opt);
      });
      taskProjectFilter.value = current;
    }

    // apply filters
    let list = [...activeCompanyTasks];
    const projFilter = taskProjectFilter?.value || '';
    const statusFilter = taskStatusFilter?.value || '';
    if (projFilter) list = list.filter((t) => String(t.project_id) === projFilter);
    if (statusFilter) list = list.filter((t) => t.status === statusFilter);

    tasksList.innerHTML = '';
    list.forEach((t) => {
      const p = activeProjects.find((x) => x.id === t.project_id);
      const row = document.createElement('div');
      row.className = 'list__item';
      row.innerHTML = `
        <div class="list__main">
          <div class="list__title">${escapeHtml(t.title)}</div>
          <div class="list__meta muted small">
            Projet: ${escapeHtml(p ? p.name : '—')} • Statut: ${escapeHtml(t.status)}
          </div>
        </div>
        <div class="list__actions">
          <button class="btn btn--secondary btn-sm" data-act="edit" data-id="${t.id}">Éditer</button>
          <button class="btn btn--ghost btn-sm" data-act="toggle" data-id="${t.id}">Toggle done</button>
        </div>
      `;
      tasksList.appendChild(row);
    });

    tasksList.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-act]');
      if (!btn) return;

      const id = Number(btn.dataset.id);
      const act = btn.dataset.act;

      if (act === 'edit') {
        const t = demo.tasks.find((x) => x.id === id);
        if (!t) return;
        if (taskId) taskId.value = String(t.id);
        if (taskTitle) taskTitle.value = t.title;
        if (taskStatus) taskStatus.value = t.status;
        if (taskDesc) taskDesc.value = t.description || '';
        if (taskProject) taskProject.value = String(t.project_id);
        toast('info', 'Édition', 'Tâche chargée dans le formulaire.');
      }

      if (act === 'toggle') {
        const t = demo.tasks.find((x) => x.id === id);
        if (!t) return;
        t.status = (t.status === 'done') ? 'todo' : 'done';
        renderAll();
        toast('success', 'OK', 'Statut mis à jour (demo).');
      }
    }, { once: true });
  }

  function renderNotifications() {
    if (!notificationsList) return;
    notificationsList.innerHTML = '';

    const list = demo.notifications
      .filter((n) => n.company_id === demo.activeCompanyId)
      .sort((a, b) => (a.created_at < b.created_at ? 1 : -1));

    list.forEach((n) => {
      const row = document.createElement('div');
      row.className = 'list__item';
      row.innerHTML = `
        <div class="list__main">
          <div class="list__title">${escapeHtml(n.message)}</div>
          <div class="list__meta muted small">${escapeHtml(n.created_at)}</div>
        </div>
        <div class="list__actions">
          <span class="badge ${n.read ? 'badge--muted' : 'badge--primary'}">${n.read ? 'Lu' : 'Nouveau'}</span>
        </div>
      `;
      notificationsList.appendChild(row);
    });
  }

  function renderAll() {
    renderTopbar();
    renderDashboard();
    renderCompanies();
    renderUsers();
    renderProjects();
    renderTasks();
    renderNotifications();
  }

  // =========================
  // Events
  // =========================
  function wireNav() {
    navItems.forEach((b) => {
      b.addEventListener('click', () => setRoute(b.dataset.route));
    });
    window.addEventListener('hashchange', () => showPage(getRoute()));
  }

  function wireForms() {
    // Companies create
    formCreateCompany?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = (companyName?.value || '').trim();
      if (!name) return;

      await sleep(150);
      const id = Math.max(0, ...demo.companies.map((c) => c.id)) + 1;
      demo.companies.push({ id, name });
      companyName.value = '';
      renderAll();
      toast('success', 'Créée', `Entreprise “${name}” (demo).`);
    });

    // Project upsert
    formUpsertProject?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = (projectName?.value || '').trim();
      if (!name) return;

      const idVal = projectId?.value ? Number(projectId.value) : null;
      const desc = (projectDesc?.value || '').trim();

      await sleep(150);

      if (idVal) {
        const p = demo.projects.find((x) => x.id === idVal);
        if (p) {
          p.name = name;
          p.description = desc;
        }
        toast('success', 'OK', 'Projet modifié (demo).');
      } else {
        const newId = Math.max(0, ...demo.projects.map((p) => p.id)) + 1;
        demo.projects.push({
          id: newId,
          company_id: demo.activeCompanyId,
          name,
          description: desc,
        });
        toast('success', 'Créé', 'Projet créé (demo).');
      }

      projectId.value = '';
      projectName.value = '';
      projectDesc.value = '';
      renderAll();
    });

    btnProjectReset?.addEventListener('click', () => {
      if (projectId) projectId.value = '';
      if (projectName) projectName.value = '';
      if (projectDesc) projectDesc.value = '';
      toast('info', 'Reset', 'Form projet réinitialisé.');
    });

    // Task upsert
    formUpsertTask?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const title = (taskTitle?.value || '').trim();
      if (!title) return;

      const idVal = taskId?.value ? Number(taskId.value) : null;
      const projId = Number(taskProject?.value || 0);
      const status = String(taskStatus?.value || 'todo');
      const desc = (taskDesc?.value || '').trim();

      await sleep(150);

      if (idVal) {
        const t = demo.tasks.find((x) => x.id === idVal);
        if (t) {
          t.title = title;
          t.project_id = projId;
          t.status = status;
          t.description = desc;
        }
        toast('success', 'OK', 'Tâche modifiée (demo).');
      } else {
        const newId = Math.max(0, ...demo.tasks.map((t) => t.id)) + 1;
        demo.tasks.push({
          id: newId,
          company_id: demo.activeCompanyId,
          project_id: projId,
          title,
          status,
          description: desc,
        });
        toast('success', 'Créée', 'Tâche créée (demo).');
      }

      taskId.value = '';
      taskTitle.value = '';
      taskDesc.value = '';
      renderAll();
    });

    btnTaskReset?.addEventListener('click', () => {
      if (taskId) taskId.value = '';
      if (taskTitle) taskTitle.value = '';
      if (taskDesc) taskDesc.value = '';
      toast('info', 'Reset', 'Form tâche réinitialisé.');
    });

    taskProjectFilter?.addEventListener('change', () => renderTasks());
    taskStatusFilter?.addEventListener('change', () => renderTasks());

    // Exports (demo)
    btnExportProjects?.addEventListener('click', () => {
      toast('info', 'Export (demo)', 'Ici on appellerait /api/exports/projects.xlsx');
    });
    btnExportTasks?.addEventListener('click', () => {
      toast('info', 'Export (demo)', 'Ici on appellerait /api/exports/tasks.xlsx');
    });

    // logout
    btnLogout?.addEventListener('click', () => {
      toast('info', 'Démo', 'En mode demo, la déconnexion recharge simplement la page.');
      location.reload();
    });
  }

  // =========================
  // Boot
  // =========================
  function enterDemoMode() {
    // Hide auth view, show app view directly
    viewAuth?.classList.add('hidden');
    viewAuth?.setAttribute('aria-hidden', 'true');
    viewApp?.classList.remove('hidden');
    viewApp?.setAttribute('aria-hidden', 'false');

    renderAll();
    wireNav();
    wireForms();

    showPage(getRoute());
    toast('success', 'Mode démo', 'Connexion bypassée. UI + données mock chargées.');
  }

  // start
  document.addEventListener('DOMContentLoaded', () => {
    enterDemoMode();
  });
})();