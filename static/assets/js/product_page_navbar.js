document.getElementById('home').addEventListener('click', function() {
    hideAllContent();
    document.getElementById('home-content').style.display = 'block';
  });
  
  document.getElementById('about').addEventListener('click', function() {
    hideAllContent();
    document.getElementById('about-content').style.display = 'block';
  });
  
  document.getElementById('contact').addEventListener('click', function() {
    hideAllContent();
    document.getElementById('contact-content').style.display = 'block';
  });
  
  function hideAllContent() {
    document.getElementById('home-content').style.display = 'none';
    document.getElementById('about-content').style.display = 'none';
    document.getElementById('contact-content').style.display = 'none';
  }
  