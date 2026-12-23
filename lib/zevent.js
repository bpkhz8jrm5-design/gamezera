/* Painted badge that pops up when a special round or event starts. zevent('dalga', 40) -> centre at 40% of the screen height. */
(function () {
  var F = {firca: 'a10f355abb2c', adim: '379b0d9cb13e', miknatis: '0220153ee3d6', langirt: 'c4495c536b4c', acik: '6a5f82d07612', yilan: '7929dd920900', balon: 'ca327328bd63', buztac: 'e63b66d34184', hedef: 'd4cd04f078fe', kap: 'eb43316676ab', top: '11025cc7bca9', sutdalga: 'af86f99ddc1e', sekerhortum: '285299562676', sakiz: '1ce74f766325', ayna: '2921e90cb39a', hortum: '25538f7119d6', alevhortum: 'bf6e86216bac', karhortum: 'db2971964ced', lavdalga: '6bc5f0da4c7e', kardalga: '91987879851b', meteor: 'ee4384bf3616', kartopu: '01722655e6d4', timsah: 'b71c3064894e', lazer: '8909e171fa23', terazi: 'b6a9ef521a1f', ahtapot: 'c28aaf59dc37', spot: '75628479aa7f', dost: 'ab8ece3bb6e7', robot: '633653c486da', yengec: '1b5a09d1d461', penguen: '71465fdded52', gayzer: '5ece46bd7711', hazine: '2c3db222897d', hirsiz: 'e5952987f11d', altin: 'dcfa5c4599fc', yildiz: '98c5286e21ab', maymun: '1e29eed70385', elmas: 'bb36fa391a00', don: '78539410a489', sis: '87ee0b5d211d', cig: '01722655e6d4', dalga: 'b6e31fee77b6', ruzgar: '3336d3574390', koko: '8fe748b18165', cift: '2220b41be579', gold: '98c5286e21ab', rain: '1200f444af70', cokus: '374a26c21f23', hizli: 'b6e932b2fd7d', kaygan: 'f458695dfb05', giant: '58a6a14fceab'}, im = null, C = {};
  function src(k) { return 'a/' + F[k] + '.webp' }
  window.zevent = function (k, y, x) {
    if (!F[k]) return;
    if (!im) { im = document.createElement('img'); im.alt = ''; im.style.cssText = 'position:fixed;left:50%;width:min(30vw,25vh,170px);aspect-ratio:1;object-fit:contain;z-index:5;pointer-events:none;opacity:0;filter:drop-shadow(0 8px 10px rgba(0,0,0,.4))'; document.body.appendChild(im) }
    im.src = src(k); im.style.top = (y || 40) + '%'; im.style.left = (x || 50) + '%'; if (!im.animate) return;
    var T = 'translate(-50%,-50%) '; im.animate([{opacity: 0, transform: T + 'scale(.2) rotate(-25deg)'}, {opacity: 1, transform: T + 'scale(1.2) rotate(6deg)', offset: .14}, {opacity: 1, transform: T + 'scale(1) rotate(0)', offset: .24}, {opacity: 1, transform: T + 'scale(1.05) rotate(2deg)', offset: .8}, {opacity: 0, transform: T + 'translateY(-30%) scale(.7)'}], {duration: 1900, easing: 'ease-out'})
  };
  /* load them quietly once the game is up, so the first badge does not come late */
  addEventListener('load', function () { setTimeout(function () { (window.ZEV || []).forEach(function (k) { C[k] = new Image(); C[k].src = src(k) }) }, 2500) })
})();
