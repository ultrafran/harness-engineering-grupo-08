const $ = selector => document.querySelector(selector)
const paths = {
  logo:'M3 8l9-5 9 5-9 5z M3 12l9 5 9-5 M3 16l9 5 9-5',
  ticket:'M3 5h18v5a2 2 0 0 0 0 4v5H3v-5a2 2 0 0 0 0-4z M15 8v1m0 3v1m0 3v1',
  chart:'M4 20V10m7 10V4m7 16v-7', plus:'M12 4v16M4 12h16',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
  reload:'M20 10a8 8 0 1 0-1 7M20 4v6h-6', x:'M5 5l14 14M19 5 5 19',
  inbox:'M3 13l3-9h12l3 9v6H3zM3 13h5l2 3h4l2-3h5',
  user:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 6 0 0 1 16 0',
  clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2',
  next:'M9 6l6 6-6 6', urgente:'M5 12l7-7 7 7M5 19l7-7 7 7',
  alta:'M5 16l7-7 7 7', media:'M5 10h14M5 15h14', baja:'M5 9l7 7 7-7'
}
const icon = name => `<svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="${paths[name]}"/></svg>`
document.querySelectorAll('[data-icon]').forEach(i => i.innerHTML = icon(i.dataset.icon))
const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const cap = s => s[0].toUpperCase()+s.slice(1)
const date = s => new Date(s).toLocaleString('es-AR',{dateStyle:'short',timeStyle:'short'})
const short = t => '#'+t.id.slice(0,6).toUpperCase()
const late = t => t.respuesta_vencida || t.resolucion_vencida ||
  Date.parse(t.primera_respuesta || t.cerrado || new Date()) > Date.parse(t.vence_respuesta) ||
  Date.parse(t.cerrado || new Date()) > Date.parse(t.vence_resolucion)
let list = [], report, reporting = false, timer
const modal = $('dialog')
function notice(message) {
  clearTimeout(timer)
  $('output').textContent = message
  $('output').hidden = false
  timer = setTimeout(() => $('output').hidden = true,4000)
}
async function api(path, method='GET', body) {
  const res = await fetch('.'+path,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  const data = await res.json()
  if (!res.ok) throw Error(data.detail || 'Error de la API')
  return data
}
async function refresh() {
  try {
    ;[list,report] = await Promise.all([api('/tickets'),api('/reportes')])
    $('#status').textContent = 'En línea'
    $('#status').className = 'online'
    render()
  } catch {
    $('#status').textContent = 'Sin conexión'
    $('#status').className = ''
    notice('No se pudo actualizar la bandeja. Volvé a intentar.')
  }
}
function render() {
  const open = list.filter(t => !t.cerrado)
  const stats = reporting ? [1,2,3].map(n => ['inbox','Abiertos · Nivel '+n,report.abiertos[n]]) :
    [['ticket','Total de tickets',list.length],['inbox','Abiertos',open.length],
     ['user','Sin asignar',open.filter(t => !t.asignado).length],['clock','SLA vencido',open.filter(late).length]]
  if (reporting) stats.push(['ticket','Cerrados',list.length-open.length])
  $('#stats').innerHTML = stats.map(([key,title,n]) =>
    `<article><i>${icon(key)}</i><div><small>${title}</small><b>${n}</b></div></article>`).join('')
  if (!reporting) return rows()
  $('#metrics').innerHTML = ['respuesta','resolucion'].map(key => {
    const r = report[key]
    return `<article>${key==='respuesta'?'Primera respuesta':'Resolución'}
      <b>${r.porcentaje===null?'Sin casos evaluables':r.porcentaje+'%'}</b>
      <progress max="100" value="${r.porcentaje??0}"></progress>
      <p>${r.cumplidos} cumplidos · ${r.incumplidos} incumplidos · ${r.pendientes} pendientes</p></article>`
  }).join('')
}
function person(name) {
  if (!name) return '<small>Sin asignar</small>'
  const initials = name.trim().split(/\s+/).slice(0,2).map(w => w[0]).join('').toUpperCase()
  return `<span class="person"><b class="avatar c${name.charCodeAt(0)%4}">${esc(initials)}</b>${esc(name)}</span>`
}
function rows() {
  const q = $('#query').value.toLowerCase().trim()
  const items = list.filter(t => (!$('#state').value || t.estado===$('#state').value) &&
    (!$('#priority').value || t.prioridad===$('#priority').value.toLowerCase()) &&
    [t.descripcion,t.cliente,t.id,short(t),t.categoria,t.asignado].join(' ').toLowerCase().includes(q))
  $('tbody').innerHTML = items.map(t => `<tr data-id="${t.id}">
    <td><button>${esc(t.descripcion)}</button><small>${short(t)} · ${esc(t.categoria)} ${!t.cerrado && late(t)?'<span class="danger">· SLA vencido</span>':''}</small></td>
    <td>${esc(t.cliente)}</td><td><span class="label ${t.prioridad}">${icon(t.prioridad)}${cap(t.prioridad)}</span></td>
    <td><span class="level">N${t.nivel}</span></td><td>${person(t.asignado)}</td>
    <td><span class="badge ${t.estado}">${cap(t.estado)}</span></td><td>${icon('next')}</td></tr>`).join('')
  $('footer').textContent = items.length ? `Mostrando ${items.length} de ${list.length} tickets` :
    list.length ? 'No hay coincidencias. Probá con otros filtros.' : 'Creá el primer ticket con el botón Nuevo ticket.'
}
function page(reports) {
  reporting = reports
  $('#inbox').hidden = reports
  $('#metrics').hidden = !reports
  $('#tickets').classList.toggle('active',!reports)
  $('#reports').classList.toggle('active',reports)
  $('h1').textContent = reports?'Reportes de SLA':'Bandeja de tickets'
  $('#new').innerHTML = reports ? icon('reload')+'Revisar SLA' : icon('plus')+'Nuevo ticket'
  if (report) render()
  refresh()
}
function show(title,html) {
  $('h2').textContent = title
  $('#body').innerHTML = html
  $('[role=alert]').textContent = ''
  if (!modal.open) modal.showModal()
}
function detail(t) {
  show('Ticket '+short(t),`
    <strong>${esc(t.cliente)} · ${esc(t.categoria)}</strong>
    <p>${esc(t.descripcion)}</p>
    <small>${cap(t.prioridad)} · Nivel ${t.nivel} · Creado el ${date(t.creado)}</small>
    ${t.cerrado?'Cerrado el '+date(t.cerrado):esc(t.nombre)+' · '+esc(t.contacto)}
    <p>Plazo de primera respuesta · ${date(t.vence_respuesta)}<br>Plazo de resolución · ${date(t.vence_resolucion)}</p>
    ${late(t)?'<b class="danger">SLA incumplido</b>':''}
    ${person(t.asignado)}
    ${t.cerrado?'':`<form class="line" data-path="asignacion"><input name="responsable" required placeholder="Responsable"><button>${t.asignado?'Reasignar':'Asignar'}</button></form>`}
    ${t.respuestas.map(r => `<div><small>${esc(r.autor)} · ${date(r.fecha)}</small><p>${esc(r.texto)}</p></div>`).join('')}
    ${t.cerrado?'':`
    ${t.asignado?'<form data-path="respuestas"><textarea required name="texto" placeholder="Escribí una respuesta"></textarea><button class="primary">Responder</button></form>':'<small>Asigná un responsable para responder.</small>'}
    <div class="line"><button id="up" ${t.nivel===3?'disabled':''}>Escalar nivel</button><button id="close" class="danger">Cerrar ticket</button></div>`}
  `)
  modal.dataset.id = t.id
  if (!t.cerrado) {
    $('#up').onclick = () => save('escalar')
    $('#close').onclick = () => {
      if (confirm('¿Cerrar el ticket? Se eliminarán el nombre y el contacto. Esta acción es definitiva.')) save('cerrar')
    }
  }
}
let busy = false
async function save(action,data) {
  if (busy) return
  busy = true
  try {
    const path = action ? '/tickets/'+modal.dataset.id+'/'+action : '/tickets'
    const t = await api(path,action==='asignacion'?'PUT':'POST',data)
    if (!action) {
      for (const id of ['#query','#state','#priority']) $(id).value=''
      modal.close()
      notice('Ticket '+short(t)+' creado')
    } else detail(t)
    await refresh()
  } catch(e) {
    $('[role=alert]').textContent = e.message
  } finally { busy = false }
}
modal.onsubmit = event => {
  event.preventDefault()
  const data = Object.fromEntries(new FormData(event.target))
  if (Object.values(data).some(v => !v.trim())) {
    $('[role=alert]').textContent = 'Completá todos los campos.'
    return
  }
  save(event.target.dataset.path,data)
}
$('#new').onclick = async () => {
  if (reporting) {
    try {
      const result = await api('/sla/revisar','POST')
      notice('Tickets actualizados: '+result.actualizados)
      await refresh()
    } catch(e) { notice(e.message) }
    return
  }
  show('Nuevo ticket',`<form>
    <small>Demo local · Usá solo datos ficticios.</small>
    <label>Cliente<input name="cliente" required></label>
    <label>Nombre<input name="nombre" required></label>
    <label>Contacto<input name="contacto" required></label>
    <label>Categoría<input name="categoria" required></label>
    <label>Prioridad<select name="prioridad"><option value="baja">Baja</option><option value="media" selected>Media</option><option value="alta">Alta</option><option value="urgente">Urgente</option></select></label>
    <label>Descripción<textarea name="descripcion" required></textarea></label>
    <button class="primary">Crear ticket</button></form>`)
}
$('tbody').onclick = e => {
  const id = e.target.closest('tr')?.dataset.id
  if (id) detail(list.find(t => t.id===id))
}
$('#dismiss').onclick = () => modal.close()
modal.onclose = () => $('#body').replaceChildren()
$('#tickets').onclick = () => page(false)
$('#reports').onclick = () => page(true)
$('#reload').onclick = refresh
for (const id of ['#query','#state','#priority']) $(id).oninput = rows
refresh()
setInterval(refresh,60000)
