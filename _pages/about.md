---
permalink: /
layout: field
title: "Qianheng (Joshua) Zhang"
redirect_from:
  - /about/
  - /about.html
---
<div class="hero">
<div class="intro">
<div class="id"><img src="/images/atlas/bio.webp" alt="Portrait of Qianheng Zhang" width="84" height="84"/><span class="label">Geography PhD student<br/>UW–Madison</span></div>
<h1>Qianheng <em>(Joshua)</em> Zhang</h1>
<p class="lead">When AI answers a geographic question, how can we tell if it got the geography right?</p>
</div>
{% include madison.html %}
<div class="bio">
<p>I test how well AI models plan a GIS analysis, write code and represent places in images. I also build graph models of food flows between U.S. counties and make interactive maps.</p>
<p>I'm a PhD student in Geography at the University of Wisconsin–Madison, advised by Song Gao in the <a href="https://geography.wisc.edu/geods/">Geospatial Data Science Lab</a>.</p>
<p>I earned two MS degrees at UW–Madison, one in Computer Sciences and one in Cartography and GIS. My BA in Geography (Data Science) is from the University of Washington in Seattle.</p>
<div class="links"><a href="mailto:{{ site.author.email }}">Email ↗</a><a href="{{site.author.googlescholar}}">Google Scholar ↗</a><a href="https://github.com/QianhengZhang">GitHub ↗</a></div>
</div>
</div>
<section>
<div class="section-title"><h2>Selected research</h2><a href="/publications/">All publications →</a></div>
<div class="row"><div class="label">Spatial bias</div><div><h3><a href="/publications/#zhang2026sec">Spatial Epistemic Collapse</a></h3><p>When a vision-language model guesses where a street photo was taken, how often does it gravitate toward familiar places? We use the Central Collapse Index to measure this bias.</p></div><small>IJGIS · Accepted, 2026</small></div>
<div class="row"><div class="label">GeoAI evaluation</div><div><h3><a href="https://doi.org/10.1111/tgis.70135">GeoAnalystBench ↗</a></h3><p>{% assign bench = site.publications | where: "work_key", "zhang2025geoanalystbench" | first %}Across <a href="{{bench.url}}.html">50 Python tasks</a>, models struggled most with spatial relationships and deciding where to locate a facility.</p></div><small>Transactions in GIS · 2025</small></div>
<div class="row"><div class="label">Food networks</div><div><h3><a href="/publications/#zhang2026foodflow">Mapping food flows between counties</a></h3><p>We model how different kinds of food move through a national network and explore alternative scenarios.</p></div><small>ACM SIGSPATIAL · Accepted, 2026</small></div>
<div class="row"><div class="label">Cartography</div><div><h3><a href="https://doi.org/10.4230/LIPIcs.GIScience.2023.93">The ethics of AI-generated maps ↗</a></h3><p>What makes an image look like a map, and what happens when the geography in it is wrong?</p></div><small>GIScience · 2023</small></div>
</section>
<section id="maps">
<div class="section-title"><h2>Maps to explore</h2><a href="/portfolio/">Map collection →</a></div>
<div class="gallery" id="collection">{% for m in site.data.atlas limit:2 %}{% include plate.html %}{% endfor %}</div>
</section>
<section class="highlights">
<h2>Highlights</h2>
<ul>
<li><time class="label" datetime="2026">2026</time><p>Our team placed <a href="https://geography.wisc.edu/geods/archives/4435">second in the ACM SIGSPATIAL OASIS challenge</a> with FireScope, a tool for answering questions about wildfires.</p></li>
<li><time class="label" datetime="2026">2026</time><p>My paper on spatial bias in AI-generated street views won <a href="https://www.aag-giss.org/awards/student-honors">first place in the AAG GISS-SG Student Honors Paper Competition</a>.</p></li>
<li><time class="label" datetime="2025">2025</time><p>Yanbing Chen and I won the NACIS student dynamic map competition’s group award for the <a href="https://geography.wisc.edu/madgeognews/2025/10/31/from-a-playlist-to-an-award-winning-lyrical-map/">Hong Kong Music Atlas</a>.</p></li>
</ul>
</section>
