"""Render real acquired candidate geography. No invented shapes; raster relief remains separate."""
import argparse,json
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    p=argparse.ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('--scale',choices=('10m','50m'),default='10m');args=p.parse_args()
    spec=json.loads((args.pack/'manifest.json').read_text())
    w,s,e,n=spec['bbox']
    fig,ax=plt.subplots(figsize=(11,11),dpi=140,facecolor='#101a22')
    ax.set_facecolor('#294653')
    countries=gpd.read_file(args.pack/f'countries-{args.scale}.geojson')
    countries.plot(ax=ax,color='#738d77',edgecolor='#ded3af',linewidth=.75)
    gpd.read_file(args.pack/f'rivers-{args.scale}.geojson').plot(ax=ax,color='#7cb5cc',linewidth=.45)
    places=gpd.read_file(args.pack/f'places-{args.scale}.geojson')
    places.plot(ax=ax,color='#dfbf83',markersize=5)
    for _,row in places.iterrows():
        if row.geometry.geom_type=='Point' and row['name'] in ("Douala","Yaoundé","Yaounde","Bamenda","Garoua","Maroua","Ngaoundere","Ngaoundéré","Abuja","Libreville","N'Djamena"):
            ax.annotate(row['name'],(row.geometry.x,row.geometry.y),xytext=(4,4),textcoords='offset points',color='#f4efe5',fontsize=8)
    ax.set(xlim=(w,e),ylim=(s,n),xticks=[],yticks=[])
    fig.suptitle('STATECRAFT  /  Afrique centrale',color='#dfbf83',fontfamily='serif',fontsize=20)
    fig.text(.10,.05,'Natural Earth • couche vectorielle candidate, limites de facto • relief séparé',color='#a8bdc2',fontsize=10)
    fig.savefig(args.pack/f'geometry-{args.scale}.png',facecolor=fig.get_facecolor(),bbox_inches='tight');plt.close(fig)
if __name__=='__main__':main()
