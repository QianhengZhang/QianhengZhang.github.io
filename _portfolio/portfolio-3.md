---
layout: cartography
title: GNN Food Flow Portal
collection: portfolio
map_image: gnnffPortal
---
## From freight zones to counties

The Freight Analysis Framework groups shipments into broad zones. Our graph neural network learns from flows between those zones and uses county features to estimate flows at a finer scale. Two questions matter for each pair of places. Is a shipment likely, and if so, how much food moves between them?

A line between two counties represents an estimate. It tells us neither the truck route nor the weight of any individual shipment. To compare county estimates with a regional total, add up all county pairs for the same year, commodity and direction.

I worked on this model with the ICICLE Food Systems team led by Song Gao. The [public repository](https://github.com/GeoDS/GNNFoodFlow) contains the model implementation and inference examples. The portal runs separately.

## Related studies

{% assign atlas_map = site.data.atlas | where: "image", page.map_image | first %}
<ul class="related-studies">
{% for key in atlas_map.works %}{% assign study = site.data.works | where: "id", key | first %}
<li><a href="/publications/#{{ study.id }}">{{ study.title | escape }}</a> · {{ study.status | capitalize }}, {{ study.year }}</li>
{% endfor %}</ul>
