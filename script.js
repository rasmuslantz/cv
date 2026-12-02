// Screenshot links still open the image when native dialogs or JavaScript are unavailable.
if (typeof HTMLDialogElement !== 'undefined') {
  const links = document.querySelectorAll('.expand');
  if (links.length) {
    const dialog = document.createElement('dialog');
    dialog.setAttribute('aria-label', 'App screenshot');
    dialog.innerHTML = '<form method="dialog"><button autofocus>Close</button></form><img alt=""><p></p>';
    document.body.append(dialog);
    for (const link of links) {
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const image = dialog.querySelector('img');
        image.src = link.href;
        image.alt = link.querySelector('img').alt;
        dialog.querySelector('p').textContent = image.alt;
        dialog.showModal();
      });
    }
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
  }
}
