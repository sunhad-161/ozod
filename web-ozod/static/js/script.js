
// Minimal mock data to populate cards and tables
const mockProducts = [
  {id:1, title:'Наушники AirLite X', price:3490, cat:'electronics', rating:4.6, cover:'🎧'},
  {id:2, title:'Термокружка SteelCup', price:990, cat:'home', rating:4.2, cover:'🥤'},
  {id:3, title:'Смарт-часы Pulse 5', price:5990, cat:'electronics', rating:4.4, cover:'⌚'},
  {id:4, title:'Гантели 2×5 кг', price:2590, cat:'sport', rating:4.8, cover:'🏋️'},
  {id:5, title:'Щётка-выпрямитель', price:1490, cat:'beauty', rating:4.1, cover:'🪮'},
  {id:6, title:'Детский конструктор', price:1290, cat:'kids', rating:4.7, cover:'🧩'},
  {id:7, title:'Автодержатель MagMount', price:790, cat:'auto', rating:4.0, cover:'🧲'},
  {id:8, title:'Колонка PocketBoom', price:2190, cat:'electronics', rating:4.5, cover:'🔊'},
  {id:9, title:'Робот-пылесос Mini', price:13990, cat:'home', rating:4.3, cover:'🤖'},
  {id:10, title:'Тонометр WristCare', price:2290, cat:'beauty', rating:4.2, cover:'🩺'}
];

const mockOrders = [
  {no:100235, client:'Иван И.', total:12480, status:'Доставлен'},
  {no:100178, client:'Мария П.', total:3490, status:'В пути'},
  {no:100099, client:'Павел С.', total:5990, status:'Оплачен'}
];

function formatPrice(p){return new Intl.NumberFormat('ru-RU').format(p) + ' ₽'}

// Header cart count
const cart = JSON.parse(localStorage.getItem('cart')||'[]');
updateCartBadge();
function updateCartBadge(){
  const el=document.getElementById('cartCount');
  if(el) el.textContent = cart.reduce((a,i)=>a+i.qty,0);
}

// Populate featured on home
const featured = document.getElementById('featuredProducts');
if(featured){
  featured.innerHTML = mockProducts.slice(0,8).map(p=>cardHTML(p)).join('');
}

function cardHTML(p){
  return `<a class="product-card" href="product.html?id=${p.id}">
    <div class="cover">${p.cover}</div>
    <div class="body">
      <div class="title">${p.title}</div>
      <div class="price">${formatPrice(p.price)}</div>
      <div class="muted">★ ${p.rating}</div>
      <button class="btn">В корзину</button>
    </div>
  </a>`
}

// Catalog logic
const grid = document.getElementById('productGrid');
if(grid){
  const params = new URLSearchParams(location.search);
  const q = (params.get('q')||'').toLowerCase();
  const cat = params.get('cat')||'';
  document.getElementById('filterCategory').value = cat;

  let items = mockProducts.filter(p =>
    (!cat || p.cat===cat) &&
    (!q || p.title.toLowerCase().includes(q))
  );

  function render(){
    const sortBy = document.getElementById('sortBy').value;
    if(sortBy==='price_asc') items.sort((a,b)=>a.price-b.price);
    if(sortBy==='price_desc') items.sort((a,b)=>b.price-a.price);
    grid.innerHTML = items.map(cardHTML).join('');
    // basic pagination placeholder
    const pag = document.getElementById('pagination');
    pag.innerHTML = `<button disabled>«</button><button class="active">1</button><button disabled>»</button>`
  }
  render();

  document.getElementById('applyFilters').onclick = () => {
    const catSel = document.getElementById('filterCategory').value;
    const min = parseInt(document.getElementById('minPrice').value||0);
    const max = parseInt(document.getElementById('maxPrice').value||1e9);
    items = mockProducts.filter(p => (!catSel || p.cat===catSel) && p.price>=min && p.price<=max);
    render();
  };
  document.getElementById('sortBy').onchange = render;
}

// Product page minimal
if(location.pathname.endsWith('product.html')){
  const id = parseInt(new URLSearchParams(location.search).get('id')||'1');
  const p = mockProducts.find(x=>x.id===id) || mockProducts[0];
  const set = (id,html)=>{ const el=document.getElementById(id); if(el) el.innerHTML = html; };
  set('productTitle', p.title);
  set('productPrice', formatPrice(p.price));
  set('productDesc', 'Краткое описание для товара «'+p.title+'». Это демо-текст макета.');
  set('category', p.cat);
  document.getElementById('productImage').textContent = p.cover;
  document.getElementById('addToCart').onclick = () => {
    const qty = parseInt(document.getElementById('qty').value||1);
    addToCart(p, qty);
    alert('Товар добавлен в корзину');
  };
  document.getElementById('buyNow').onclick = () => {
    addToCart(p, 1);
    location.href='checkout.html';
  }
}

function addToCart(p, qty){
  const idx = cart.findIndex(i=>i.id===p.id);
  if(idx>=0) cart[idx].qty += qty;
  else cart.push({id:p.id, title:p.title, price:p.price, cover:p.cover, qty});
  localStorage.setItem('cart', JSON.stringify(cart));
  updateCartBadge();
}

// Cart page
const cartItems = document.getElementById('cartItems');
if(cartItems){
  function renderCart(){
    if(cart.length===0){ cartItems.innerHTML = '<p>Корзина пуста.</p>'; updateTotals(); return; }
    cartItems.innerHTML = cart.map(item => `<div class="cart-item">
        <div class="cover">${item.cover}</div>
        <div>
          <div><strong>${item.title}</strong></div>
          <div class="muted">Цена: ${formatPrice(item.price)}</div>
        </div>
        <div>
          <input type="number" min="1" value="${item.qty}" data-id="${item.id}" class="qty">
          <button class="btn small remove" data-id="${item.id}">Удалить</button>
        </div>
      </div>`).join('');
    cartItems.querySelectorAll('.qty').forEach(inp=>{
      inp.onchange = () => {
        const it = cart.find(i=>i.id==inp.dataset.id); it.qty = parseInt(inp.value||1);
        localStorage.setItem('cart', JSON.stringify(cart)); updateTotals(); updateCartBadge();
      };
    });
    cartItems.querySelectorAll('.remove').forEach(btn=>{
      btn.onclick = () => {
        const i = cart.findIndex(x=>x.id==btn.dataset.id); cart.splice(i,1);
        localStorage.setItem('cart', JSON.stringify(cart)); renderCart(); updateCartBadge();
      };
    });
    updateTotals();
  }
  function updateTotals(){
    const sum = cart.reduce((a,i)=>a+i.price*i.qty,0);
    const el1=document.getElementById('sumItems'), el2=document.getElementById('sumTotal');
    if(el1) el1.textContent = formatPrice(sum);
    if(el2) el2.textContent = formatPrice(sum);
  }
  renderCart();
}

// Admin tables
const ap = document.getElementById('adminProducts');
if(ap){
  const body = ap.querySelector('tbody');
  body.innerHTML = mockProducts.map(p=>`<tr>
    <td>${p.id}</td><td>${p.title}</td><td>${formatPrice(p.price)}</td><td>Активен</td>
    <td><button class="btn small">Изм.</button> <button class="btn small">Удалить</button></td>
  </tr>`).join('');
}
const ao = document.getElementById('adminOrders');
if(ao){
  const body = ao.querySelector('tbody');
  body.innerHTML = mockOrders.map(o=>`<tr>
    <td>${o.no}</td><td>${o.client}</td><td>${formatPrice(o.total)}</td><td>${o.status}</td>
    <td><button class="btn small">Открыть</button></td>
  </tr>`).join('');
}

// Tiny mobile nav toggle (only visual for mock)
const toggle = document.querySelector('.nav-toggle');
if(toggle){
  toggle.onclick = () => {
    const nav = document.querySelector('.nav');
    nav.style.display = nav.style.display === 'flex' ? 'none' : 'flex';
  };
}
