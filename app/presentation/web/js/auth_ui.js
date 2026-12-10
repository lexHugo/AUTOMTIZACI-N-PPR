(function () {
  async function inicializarSesionUI() {
    try {
      const res = await fetch('/api/v1/auth/me');
      if (res.status === 401) {
        window.location.href = '/login';
        return;
      }
      if (!res.ok) return;

      const user = await res.json();
      const puedeCrear = Array.isArray(user.permisos) && user.permisos.includes('C');

      // Ocultar enlaces y tarjetas de Carga de Datos para roles sin permiso C
      if (!puedeCrear) {
        document.querySelectorAll('a[href="/cargas"]').forEach(el => {
          el.classList.add('hidden');
        });
      }

      // Agregar badge de usuario/rol y botón Cerrar Sesión en el header
      const headerNav = document.querySelector('header .flex.items-center.gap-2.flex-wrap');
      if (headerNav && !document.getElementById('authUserBadge')) {
        const wrapper = document.createElement('div');
        wrapper.id = 'authUserBadge';
        wrapper.className = 'flex items-center gap-1.5 ml-1 pl-2 border-l border-white/25';

        const badge = document.createElement('span');
        badge.className = 'px-2.5 py-1 rounded-xl bg-white/15 text-white text-[11px] font-semibold flex items-center gap-1.5';
        badge.innerHTML = `<i class="fa-solid fa-user-shield text-emerald-300"></i> <span>${user.username} (${user.rol})</span>`;

        const btnLogout = document.createElement('button');
        btnLogout.type = 'button';
        btnLogout.title = 'Cerrar sesión';
        btnLogout.className = 'px-2.5 py-1 rounded-xl bg-rose-500/80 hover:bg-rose-600 text-white text-[11px] font-semibold transition flex items-center gap-1 cursor-pointer';
        btnLogout.innerHTML = '<i class="fa-solid fa-right-from-bracket"></i> <span>Salir</span>';
        btnLogout.addEventListener('click', async () => {
          await fetch('/api/v1/auth/logout', { method: 'POST' });
          window.location.href = '/login';
        });

        wrapper.appendChild(badge);
        wrapper.appendChild(btnLogout);
        headerNav.appendChild(wrapper);
      }
    } catch (e) {
      console.log('No se pudo verificar sesión:', e);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', inicializarSesionUI);
  } else {
    inicializarSesionUI();
  }
})();
