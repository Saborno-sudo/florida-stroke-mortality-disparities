"""Florida stroke mortality disparity analysis (CDC NVSS, 2022–2024).

Author: Sabrina Akter | Date: 2026-11-22 | Contact: sabrina127@usf.edu
Script: analyze_florida_stroke.py
Purpose: Clean CDC rates, rank 67 counties, quantify subgroup rate ratios,
and create reproducible figures and a Florida county choropleth.
Run: python analyze_florida_stroke.py
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data' / 'cdc_florida_stroke_2022_2024.csv'
OUT = BASE / 'figures'
OUT.mkdir(exist_ok=True)

def load_data() -> pd.DataFrame:
    """Load CDC records and coerce suppressed/non-numeric rates to NaN."""
    df = pd.read_csv(DATA, dtype={'LocationID': str}, low_memory=False)
    df['rate'] = pd.to_numeric(df['Data_Value'], errors='coerce')
    df['fips'] = df['LocationID'].str.zfill(5)
    return df

def select_rates(df: pd.DataFrame, sex: str = 'Overall', race: str = 'Overall', level: str = 'County') -> pd.DataFrame:
    """Return one rate per geography for the requested subgroup."""
    return df.loc[(df.GeographicLevel == level) & (df.Stratification1 == sex) & (df.Stratification2 == race)].copy()

def county_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Rank all counties, calculate sex and Black/White rate ratios."""
    overall = select_rates(df)[['LocationDesc','fips','rate']].rename(columns={'rate':'overall_rate'})
    for sex, race, name in [('Male','Overall','male'),('Female','Overall','female'),('Overall','Black','black'),('Overall','White','white'),('Overall','Hispanic','hispanic')]:
        sub = select_rates(df, sex, race)[['fips','rate']].rename(columns={'rate':name+'_rate'})
        overall = overall.merge(sub, on='fips', how='left', validate='one_to_one')
    overall['rank_highest'] = overall['overall_rate'].rank(ascending=False, method='min').astype('Int64')
    for numerator, denominator, name in [('male','female','male_female'),('black','white','black_white')]:
        denom = overall[denominator+'_rate'].replace(0,np.nan)
        overall[name+'_ratio'] = overall[numerator+'_rate'] / denom
        overall[name+'_difference'] = overall[numerator+'_rate'] - overall[denominator+'_rate']
    return overall.sort_values('rank_highest')

def draw_county_map(summary: pd.DataFrame) -> bool:
    """Draw true Florida county polygons using optional public-domain US Census-derived boundaries.

    The basemap-data UScounties shapefile is an optional environment dependency.
    If absent, produce a county-centroid bubble map instead (clearly labeled).
    """
    try:
        import shapefile
        from mpl_toolkits.basemap import basemap_datadir
        shp = Path(basemap_datadir) / 'UScounties.shp'
        if not shp.exists(): raise FileNotFoundError(str(shp))
        reader = shapefile.Reader(str(shp), encoding='latin1')
        fields = [f[0] for f in reader.fields[1:]]
        patches=[]; values=[]
        rates=dict(zip(summary.fips,summary.overall_rate))
        for shape_rec in reader.iterShapeRecords():
            rec=dict(zip(fields,shape_rec.record))
            if str(rec.get('STATE','')).strip().upper() != 'FL': continue
            fips=str(rec.get('FIPS','')).zfill(5)
            val=rates.get(fips,np.nan)
            points=shape_rec.shape.points
            boundaries=list(shape_rec.shape.parts)+[len(points)]
            for a,b in zip(boundaries[:-1],boundaries[1:]):
                if b-a>=3:
                    patches.append(Polygon(points[a:b],closed=True));values.append(val)
        if not patches: raise ValueError('No Florida polygons found')
        fig,ax=plt.subplots(figsize=(8,8));pc=PatchCollection(patches,cmap='YlOrRd',edgecolor='#555',linewidth=.28)
        pc.set_array(np.ma.masked_invalid(np.array(values,dtype=float)));ax.add_collection(pc)
        ax.autoscale_view();ax.set_aspect('equal');ax.axis('off');fig.colorbar(pc,ax=ax,shrink=.65,label='Age-adjusted, spatially smoothed rate / 100,000')
        ax.set_title('Stroke mortality by Florida county (2022–2024)')
        fig.savefig(OUT/'florida_county_choropleth.png',dpi=200,bbox_inches='tight');plt.close(fig)
        return True
    except (ImportError,FileNotFoundError,ValueError) as exc:
        print('County polygons unavailable:',exc)
        coords=select_rates(load_data())[['fips','X_lon','Y_lat']]
        dat=summary.merge(coords,on='fips')
        fig,ax=plt.subplots(figsize=(7,7));s=ax.scatter(dat.X_lon,dat.Y_lat,c=dat.overall_rate,cmap='YlOrRd',s=95,edgecolors='black',linewidths=.25)
        fig.colorbar(s,ax=ax,label='Rate / 100,000');ax.set_title('Florida county centroid map (not a choropleth)')
        ax.set_xlabel('Longitude');ax.set_ylabel('Latitude');fig.savefig(OUT/'florida_county_centroids.png',dpi=200,bbox_inches='tight');plt.close(fig)
        return False

def make_figures(summary: pd.DataFrame, df: pd.DataFrame) -> None:
    """Produce ranked rates, Pinellas reference-line chart, and ratio comparisons."""
    state=float(select_rates(df,level='State').rate.iloc[0])
    ranked=summary.dropna(subset=['overall_rate']).sort_values('overall_rate')
    fig,ax=plt.subplots(figsize=(10,12))
    colors=['#e76f51' if x=='Pinellas County' else '#497fa5' for x in ranked.LocationDesc]
    ax.barh(ranked.LocationDesc,ranked.overall_rate,color=colors)
    ax.axvline(state,color='#b3261e',ls='--',lw=2,label=f'Florida state rate: {state:.1f}')
    ax.set_xlabel('Deaths per 100,000');ax.set_title('Florida county stroke mortality rankings');ax.legend();ax.tick_params(axis='y',labelsize=6)
    fig.tight_layout();fig.savefig(OUT/'county_rankings.png',dpi=180);plt.close(fig)
    pin=summary.loc[summary.LocationDesc=='Pinellas County'].iloc[0]
    groups=['Overall','Male','Female','White','Black','Hispanic']
    values=[pin.overall_rate,pin.male_rate,pin.female_rate,pin.white_rate,pin.black_rate,pin.hispanic_rate]
    fig,ax=plt.subplots(figsize=(8,4.5));bars=ax.bar(groups,values,color=['#4b799a','#4b799a','#4b799a','#78a98c','#b35c60','#78a98c'])
    ax.axhline(state,color='#b3261e',ls='--',lw=2,label=f'Florida overall: {state:.1f}')
    for bar,v in zip(bars,values):
        if pd.notna(v):ax.text(bar.get_x()+bar.get_width()/2,v+2,f'{v:.1f}',ha='center',fontsize=9)
    ax.set_ylim(0,max([v for v in values if pd.notna(v)]+[state])*1.25)
    ax.set_ylabel('Deaths per 100,000');ax.set_title('Pinellas County subgroup rates');ax.legend();fig.tight_layout();fig.savefig(OUT/'pinellas_vs_florida.png',dpi=200);plt.close(fig)
    for col,title,out in [('male_female_ratio','Male / female rate ratio','sex_disparity_ratios.png'),('black_white_ratio','Black / White rate ratio','racial_disparity_ratios.png')]:
        sub=summary.dropna(subset=[col]).nlargest(12,col).sort_values(col)
        fig,ax=plt.subplots(figsize=(8,5));ax.barh(sub.LocationDesc,sub[col],color='#648ba5')
        ax.axvline(1,color='#333',ls='--');ax.set_xlabel('Rate ratio (1 = equal rates)');ax.set_title('Top 12 counties: '+title)
        fig.tight_layout();fig.savefig(OUT/out,dpi=180);plt.close(fig)

def main() -> None:
    """Run entire analysis and write cleaned outputs."""
    df=load_data();summary=county_summary(df)
    summary.to_csv(BASE/'data'/'florida_county_summary.csv',index=False)
    pin=summary[summary.LocationDesc=='Pinellas County'].iloc[0]
    state=float(select_rates(df,level='State').rate.iloc[0]);make_figures(summary,df)
    choropleth=draw_county_map(summary)
    print(f'Counties: {len(summary)} | Florida rate: {state:.1f} | Pinellas rate: {pin.overall_rate:.1f}')
    print(f'Pinellas rank (highest first): {pin.rank_highest} | male/female: {pin.male_female_ratio:.2f} | Black/White: {pin.black_white_ratio:.2f}')
    print(f'Choropleth created: {choropleth}')
    print('Missing subgroup ratios:',summary[['male_female_ratio','black_white_ratio']].isna().sum().to_dict())
if __name__=='__main__':main()
