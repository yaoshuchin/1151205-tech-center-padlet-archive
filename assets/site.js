(function () {
  // Lightbox for images
  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const lbCap = document.getElementById('lightbox-caption');
  const lbClose = document.getElementById('lightbox-close');

  if (lb && lbImg) {
    document.addEventListener('click', function (e) {
      const img = e.target.closest('.zoomable-img');
      if (img) {
        lbImg.src = img.src;
        if (lbCap) lbCap.textContent = img.getAttribute('data-caption') || img.alt || '';
        lb.classList.add('open');
      }
    });
    const closeLb = () => lb.classList.remove('open');
    if (lbClose) lbClose.addEventListener('click', closeLb);
    lb.addEventListener('click', function (e) {
      if (e.target === lb) closeLb();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeLb();
    });
  }

  // Board page controls
  const boardSearch = document.getElementById('board-search');
  if (boardSearch) {
    boardSearch.addEventListener('input', function () {
      const q = this.value.trim().toLowerCase();
      document.querySelectorAll('.post-card').forEach(function (card) {
        const text = (card.getAttribute('data-search') || card.textContent || '').toLowerCase();
        card.classList.toggle('hidden-by-filter', q !== '' && !text.includes(q));
      });
    });
  }

  const toggleLayoutBtn = document.getElementById('toggle-layout');
  const boardContainer = document.getElementById('board-posts-container');
  if (toggleLayoutBtn && boardContainer) {
    toggleLayoutBtn.addEventListener('click', function () {
      const isCols = boardContainer.classList.contains('columns-wrap');
      boardContainer.classList.toggle('columns-wrap', !isCols);
      boardContainer.classList.toggle('grid-wrap', isCols);
      this.textContent = isCols ? '切換為分欄模式' : '切換為網格模式';
    });
  }

  const toggleBgBtn = document.getElementById('toggle-bg');
  const canvas = document.getElementById('board-canvas');
  if (toggleBgBtn && canvas) {
    toggleBgBtn.addEventListener('click', function () {
      const clean = canvas.classList.toggle('clean-mode');
      this.textContent = clean ? '顯示原始背景' : '純淨淺色背景';
    });
  }
})();
