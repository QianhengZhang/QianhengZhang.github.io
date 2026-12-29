---
layout: field
summary: "Education, research roles, honors and service of Qianheng Zhang, a Geography PhD student at the University of Wisconsin–Madison."
title: "Curriculum vitae"
permalink: /cv/
redirect_from:
  - /resume
---
<div class="cv">
<h1>Curriculum vitae</h1>
<p class="lead">Qianheng (Joshua) Zhang · Geography, UW–Madison</p>
<p class="contact print-only">{{ site.author.email | escape }} · {{ site.url }} · {{ site.author.orcid }}</p>
<div class="links"><a href="/publications/">Publications</a><a href="/talks/">Talks</a><a href="https://www.linkedin.com/in/qianheng-zhang/">LinkedIn ↗</a><a href="mailto:{{site.author.email}}">Email</a></div>
<section><h2>Education</h2>
<p><b>PhD in Geography</b> · University of Wisconsin–Madison, in progress<br>Advisor · Song Gao</p>
<p><b>MS in Computer Sciences</b> · University of Wisconsin–Madison, 2026</p>
<p><b>MS in Cartography and Geographic Information Systems</b> · University of Wisconsin–Madison, 2025<br><a href="https://digital.library.wisc.edu/1793/95184">Thesis on urban coyote ecology in Los Angeles</a></p>
<p><b>BA in Geography (Data Science)</b> · University of Washington, Seattle, 2023</p></section>
<section class="flows"><h2>Selected experience</h2>
<p><b>GeoDS Lab, UW–Madison</b> · 2024–present<br>Lead researcher on <a href="https://doi.org/10.1111/tgis.70135">GeoAnalystBench</a> and, since 2025, on <a href="/publications/#zhang2026sec">Spatial Epistemic Collapse</a> (accepted by IJGIS in 2026).</p>
<p><b>NSF ICICLE Institute</b> · 2025–present<br>Lead developer for <a href="https://github.com/GeoDS/GNNFoodFlow">GNNFoodFlow</a>, a collaboration with Ohio State University on food flow prediction between U.S. counties.</p>
<p><b>Humanistic GIS Lab, University of Washington</b> · 2022–2023<br>Research assistant working with Bo Zhao on web mapping and on the generation and detection of synthetic satellite imagery.</p>
<p><b>Urban wildlife and human mobility</b> · 2024–present<br>I studied how human mobility relates to community reports of coyotes in Los Angeles County, including how people’s presence can affect what gets recorded.</p>
{% assign science_agent = site.data.works | where: 'id', 'chen2025scienceagentbench' | first %}
<p><b>ScienceAgentBench</b> · 2024<br>Research assistant on a benchmark for language agents performing data-driven scientific discovery. <a href="{{ science_agent.url | escape }}">ICLR 2025</a></p>
</section>
<section><h2>Selected honors</h2>
<p>2026　<a href="https://geography.wisc.edu/geods/archives/4435">Runner-up, ACM SIGSPATIAL OASIS Student Challenge</a> · Team FirePatroller</p>
<p>2026　<a href="https://geography.wisc.edu/geods/archives/4333">First place, AAG GISS-SG Student Honors Paper Competition</a></p>
<p>2026　IGIF Scholarship Award</p>
<p>2025　<a href="https://nacis.org/awards/student-dynamic-map-competition/">NACIS Best Student Dynamic Map, Group</a> · Hong Kong Music Atlas with Yanbing Chen</p>
<p>2025　NSF Student and Early Career Scholarship</p>
<p>2025　Trewartha Research Award, UW–Madison</p>
<p>2024　I-GUIDE Summer School Travel Award</p>
<p>2024　Esri User Conference Student Assistantship</p>
</section>
<section><h2>Technical skills</h2>
<p><b>GIS and data</b> · ArcGIS Pro, ArcPy, QGIS, GeoPandas, PostGIS, SQL</p>
<p><b>Programming and modeling</b> · Python, R, JavaScript, Java, PyTorch, PyTorch Geometric, Hugging Face Transformers</p>
<p><b>Infrastructure</b> · HPC clusters, Git, Docker</p>
</section>
<section><h2>Service</h2>
<p>Peer review for GIScience journals and ACM SIGSPATIAL workshops. Undergraduate research mentoring in the GeoDS Lab.</p></section>
</div>
