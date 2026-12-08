import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path

st.set_page_config(page_title='Behind the Bite', page_icon='🌱', layout='wide')
ROOT = Path(__file__).parent
GREEN = '#287D5A'
FILES = {'Protein shakes': ('foodintel_shakes_products.csv','foodintel_shakes_ingredients.csv','foodintel_shakes_similarity.csv'), 'Plant-based burgers': ('foodintel_processed_products.csv','foodintel_ingredient_summary.csv','foodintel_similarity_matrix.csv')}
NUT = {'protein_g':'Protein (g)','fat_g':'Total fat (g)','carbs_g':'Carbohydrates (g)','calories_kcal':'Energy (kcal)','sugar_g':'Sugar (g)','fiber_g':'Fiber (g)','sodium_mg':'Sodium (mg)','saturated_fat_g':'Saturated fat (g)','protein_efficiency':'Protein per 100 kcal (g)'}
PAGES = ['Overview','Product Explorer','Competitive Benchmarking','Market Positioning','Innovation Insights','Methodology']
st.markdown('''<style>.block-container{padding-top:2rem;max-width:1400px}[data-testid="stMetric"]{background:rgba(40,125,90,.07);border:1px solid rgba(40,125,90,.18);padding:16px;border-radius:12px}.hero{background:#183F32;color:#fff;padding:32px;border-radius:18px;margin-bottom:20px}.hero h1{color:#fff;margin:8px 0;font-size:2.4rem}.hero p{color:#dcebdd;margin:0}.hero small{color:#b9d5bd;letter-spacing:2px}</style>''',unsafe_allow_html=True)

@st.cache_data
def load(category):
    a,b,c=FILES[category]
    d=pd.read_csv(ROOT/a,dtype={'fdcId':str,'gtinUpc':str})
    i=pd.read_csv(ROOT/b,index_col=0)
    s=pd.read_csv(ROOT/c,index_col=0)
    s.index=s.index.astype(str); s.columns=s.columns.astype(str)
    for k in NUT:
        if k in d: d[k]=pd.to_numeric(d[k],errors='coerce')
    if 'protein_efficiency' not in d:
        d['protein_efficiency']=100*d.protein_g/d.calories_kcal.where(d.calories_kcal>0)
    d['brandOwner']=d.brandOwner.fillna('Unknown owner')
    d['description']=d.description.fillna('Unnamed product')
    if not d.fdcId.is_unique or set(d.fdcId)!=set(s.index) or set(d.fdcId)!=set(s.columns):
        raise ValueError('Product identifiers and similarity matrix do not align.')
    return d,i,s

def human(x): return str(x).replace('_',' ').capitalize()
def fmt(x): return 'Not reported' if pd.isna(x) else f'{x:,.2f}'.rstrip('0').rstrip('.')
def table(d): st.dataframe(d,use_container_width=True,hide_index=True)
def download(d,name): st.download_button('Download CSV',d.to_csv(index=False).encode(),name,'text/csv')
def go(page): st.session_state.nav=page

st.sidebar.title('🌱 Behind the Bite')
st.sidebar.caption('DISCOVER · COMPARE · INNOVATE')
category=st.sidebar.selectbox('Product category',list(FILES))
page=st.sidebar.radio('Workspace',PAGES,key='nav')
st.sidebar.divider()
st.sidebar.markdown('**Data source:** USDA FoodData Central')
st.sidebar.caption('Developed by Shayanti Minj · UC Berkeley School of Information · INFO 206B')
try: df,ingredients,sim=load(category)
except Exception as e:
    st.error(f'Unable to load category data: {e}'); st.stop()
features=[k for k in ingredients.index if k in df.columns]
metrics={k:v for k,v in NUT.items() if k in df.columns}
basis='USDA standardized nutrient values; no per-serving conversion. For beverages, the mass/volume basis has not been independently verified.' if category=='Protein shakes' else 'Nutrient values per 100 g as used in the original burger analysis.'
labels=(df.set_index('fdcId').brandOwner+' | '+df.set_index('fdcId').description).to_dict()
def label(k): return f'{labels[k]} | {k}'
def ingredient_chart(data):
    p=data.rename_axis('feature').reset_index(); p['Ingredient']=p.feature.map(human)
    chart=alt.Chart(p).mark_bar(color=GREEN,cornerRadiusEnd=3).encode(x=alt.X('Prevalence (%):Q',scale=alt.Scale(domain=[0,100]),title='Records containing ingredient (%)'),y=alt.Y('Ingredient:N',sort='-x',title=None),tooltip=['Ingredient','Product count','Prevalence (%)']).properties(height=max(180,25*len(p)))
    st.altair_chart(chart,use_container_width=True)
def product_metrics(r):
    cols=st.columns(4)
    keys=['protein_g','calories_kcal','sugar_g' if category=='Protein shakes' else 'fiber_g','protein_efficiency' if category=='Protein shakes' else 'sodium_mg']
    for col,k in zip(cols,keys):
        if k in r: col.metric(NUT[k],fmt(r[k]))
    st.caption(basis)

if page=='Overview':
    st.markdown('<div class="hero"><small>COMPETITIVE INTELLIGENCE / FOOD & BEVERAGE</small><h1>Behind the Bite</h1><p>Turn ingredient lists and nutrition labels into competitive insights. Discover similar products, compare nutritional profiles and explore formulation opportunities.</p></div>',unsafe_allow_html=True)
    st.subheader(category+' intelligence')
    st.caption('INFO 206B final project · Protein shakes are the primary case study; burgers demonstrate an additional category.')
    for col,(name,value) in zip(st.columns(4),[('Product records',len(df)),('Brand owners',df.brandOwner.nunique()),('Ingredient features',len(features)),('Similarity entries',f'{sim.size:,}')]): col.metric(name,value)
    for col,(name,desc,target) in zip(st.columns(3),[('Discover','Search products and ingredients.','Product Explorer'),('Compare','Find similar formulations.','Competitive Benchmarking'),('Innovate','Explore formulation hypotheses.','Innovation Insights')]):
        with col:
            st.markdown('**'+name+'**'); st.caption(desc); st.button('Open '+name,on_click=go,args=(target,),use_container_width=True)
    st.subheader('Ingredient landscape')
    ingredient_chart(ingredients.sort_values('Prevalence (%)',ascending=False).head(10))
    st.caption('Two category-specific datasets · Exploratory research prototype')

elif page=='Product Explorer':
    st.title('Product Explorer'); st.caption(basis)
    q=st.text_input('Search products, owners or ingredients',placeholder='Try whey protein, Premier or pea protein')
    owners=st.multiselect('Brand owners',sorted(df.brandOwner.unique()))
    with st.expander('Advanced filters',expanded=True):
        a,b=st.columns(2)
        include=a.multiselect('Must contain all selected ingredients',features,format_func=human,key=category+'inc')
        exclude=b.multiselect('Exclude any selected ingredients',features,format_func=human,key=category+'exc')
        use_p=a.checkbox('Set minimum protein'); min_p=a.number_input('Minimum protein (g)',min_value=0.0,value=5.0,disabled=not use_p)
        limit='sugar_g' if category=='Protein shakes' else 'sodium_mg'
        use_l=b.checkbox('Set maximum '+NUT[limit]); max_l=b.number_input('Maximum '+NUT[limit],min_value=0.0,value=5.0 if limit=='sugar_g' else 400.0,disabled=not use_l)
    d=df.copy()
    if q: d=d[d[['description','brandOwner','ingredients']].fillna('').astype(str).apply(lambda x:x.str.contains(q,case=False,regex=False)).any(axis=1)]
    if owners: d=d[d.brandOwner.isin(owners)]
    for k in include: d=d[d[k]==1]
    for k in exclude: d=d[d[k]==0]
    if use_p: d=d[d.protein_g>=min_p]
    if use_l: d=d[d[limit]<=max_l]
    st.metric('Matching records',len(d)); st.caption('Missing nutrient values do not pass active nutrient filters.')
    table(d[['description','brandOwner']+list(metrics)].rename(columns={'description':'Product','brandOwner':'Brand owner',**metrics}).round(2))
    download(d,'foodintel_filtered.csv')
    if not d.empty:
        selected=st.selectbox('Inspect a product',d.fdcId.tolist(),format_func=label,key=category+'detail')
        r=d.set_index('fdcId').loc[selected]; product_metrics(r)
        st.write('Serving size:',r.servingSize,r.servingSizeUnit)
        with st.expander('Full ingredient declaration'): st.write(r.ingredients)
        st.write('Detected features:',', '.join(human(k) for k in features if r[k]==1) or 'None detected')

elif page=='Competitive Benchmarking':
    st.title('Competitive Benchmarking'); st.write('Find products with similar nutritional and ingredient profiles.')
    ids=df.fdcId.tolist(); preferred=df[df.brandOwner.str.contains('Premier Nutrition' if category=='Protein shakes' else 'Beyond Meat',case=False,regex=False)].fdcId.tolist()
    selected=st.selectbox('Reference product',ids,index=ids.index(preferred[0]) if preferred else 0,format_func=label,key=category+'ref')
    a,b,c=st.columns(3); n=a.slider('Number of matches',3,10,5); external=b.checkbox('Exclude same brand owner',True); diverse=c.checkbox('One result per brand owner',False)
    r=df.set_index('fdcId').loc[selected]; st.subheader(r.description); st.caption(r.brandOwner); product_metrics(r)
    d=df[df.fdcId!=selected].copy(); d['Similarity']=d.fdcId.map(sim.loc[selected]); d=d.dropna(subset=['Similarity'])
    if external: d=d[d.brandOwner!=r.brandOwner]
    d=d.sort_values('Similarity',ascending=False)
    if diverse: d=d.drop_duplicates('brandOwner')
    d=d.head(n).copy()
    if d.empty: st.warning('No matches under these filters.'); st.stop()
    d['Rank']=range(1,len(d)+1); d['Match']=d.Rank.astype(str)+'. '+d.brandOwner.str.slice(0,38)
    st.subheader('Closest matches')
    chart=alt.Chart(d).mark_bar(color=GREEN,cornerRadiusEnd=3).encode(x=alt.X('Similarity:Q',scale=alt.Scale(domain=[0,1])),y=alt.Y('Match:N',sort=alt.SortField('Rank',order='ascending'),title=None),tooltip=['description','brandOwner',alt.Tooltip('Similarity:Q',format='.3f')]).properties(height=35*len(d))
    st.altair_chart(chart,use_container_width=True)
    table(d[['Rank','brandOwner','description','Similarity','protein_g','calories_kcal']].rename(columns={'brandOwner':'Brand owner','description':'Product',**NUT}).round(3))
    st.caption('Cosine similarity is a feature-based score, not a probability or validated relevance measure.')
    st.subheader('Nutritional benchmark')
    bench=pd.DataFrame({'Reference':r[list(metrics)].astype(float),'Match median':d[list(metrics)].median(),'Category median':df[list(metrics)].median()})
    bench['Attribute']=bench.index.map(metrics); table(bench[['Attribute','Reference','Match median','Category median']].round(2))
    k=st.selectbox('Compare nutrient',list(metrics),format_func=metrics.get,key=category+'nut')
    p=bench.loc[k,['Reference','Match median','Category median']].rename('Value').reset_index(); p.columns=['Group','Value']; p.Value=pd.to_numeric(p.Value,errors='coerce')
    st.altair_chart(alt.Chart(p).mark_bar(color=GREEN).encode(x=alt.X('Group:N',sort=None),y=alt.Y('Value:Q',title=metrics[k]),tooltip=['Group','Value']).properties(height=240),use_container_width=True)
    st.subheader('Formulation research opportunities')
    goals={'protein_g':1,'fiber_g':1,'sodium_mg':-1,'saturated_fat_g':-1,'calories_kcal':-1}
    if category=='Protein shakes': goals.update({'sugar_g':-1,'protein_efficiency':1})
    opportunities=[]
    for k,direction in goals.items():
        if k not in bench.index: continue
        current,target=bench.loc[k,['Reference','Match median']]
        if pd.notna(current) and pd.notna(target) and (target-current)*direction>0:
            opportunities.append({'Attribute':metrics[k],'Direction':'Increase' if direction==1 else 'Reduce','Current':current,'Match median':target,'Difference':abs(target-current)})
    if opportunities: table(pd.DataFrame(opportunities).round(2))
    else: st.info('No directional gaps under the selected comparison group.')
    st.caption('Exploratory comparison against selected matches, not validated nutritional targets.')
    with st.expander('Ingredient comparison'):
        p=pd.DataFrame({'Ingredient':[human(k) for k in features],'Reference detected':[bool(r[k]) for k in features],'Matches detected (%)':[100*d[k].mean() for k in features]}); table(p.round(1))
    download(d,'foodintel_matches.csv')

elif page=='Market Positioning':
    st.title('Market Positioning'); st.caption(basis)
    a,b=st.columns(2); keys=list(metrics)
    x=a.selectbox('Horizontal axis',keys,index=keys.index('sugar_g' if category=='Protein shakes' else 'sodium_mg'),format_func=metrics.get,key=category+'x'); y=b.selectbox('Vertical axis',keys,index=keys.index('protein_g'),format_func=metrics.get,key=category+'y')
    p=df.dropna(subset=[x,y]).copy(); st.caption(f'{len(p)} of {len(df)} records have both values. Overlapping points may represent variants.')
    chart=alt.Chart(p).mark_circle(size=90,opacity=.7,color=GREEN).encode(x=alt.X(x+':Q',title=metrics[x]),y=alt.Y(y+':Q',title=metrics[y]),tooltip=['description','brandOwner',alt.Tooltip(x+':Q',title=metrics[x]),alt.Tooltip(y+':Q',title=metrics[y])]).properties(height=430).interactive()
    st.altair_chart(chart,use_container_width=True)
    st.caption('Explore relative product positioning; the sample is not representative of the full market.')
    if category=='Protein shakes':
        st.subheader('Protein efficiency leaders'); table(df.nlargest(10,'protein_efficiency')[['brandOwner','description','protein_efficiency']].rename(columns={'brandOwner':'Brand owner','description':'Product',**NUT}).round(2))

elif page=='Innovation Insights':
    st.title('Innovation Insights'); st.write('Explore detected ingredient patterns and generate formulation research hypotheses.')
    groups={'Protein sources':['whey_protein','milk_protein','casein','pea_protein','soy_protein','rice_protein','hemp_protein','collagen','filtered_milk','wheat_protein','faba_protein','mycoprotein','black_bean','chickpea','hemp','lentil','soy_flour','pea_flour','quinoa'],'Sweeteners':['sugar','sucralose','stevia','monk_fruit','acesulfame_potassium','erythritol','allulose'],'Stabilizers':['carrageenan','gellan_gum','xanthan_gum','guar_gum','cellulose_gum','pectin','methylcellulose','starch','cellulose'],'Oils':[k for k in features if k.endswith('_oil')]}
    group=st.selectbox('Ingredient group',['All ingredients']+[g for g,ks in groups.items() if set(ks)&set(features)])
    p=ingredients if group=='All ingredients' else ingredients.loc[ingredients.index.isin(groups[group])]
    ingredient_chart(p); table(p.rename_axis('Ingredient').reset_index().assign(Ingredient=lambda x:x.Ingredient.map(human)))
    threshold=st.slider('Low prevalence threshold (%)',0,50,10)
    rare=p[p['Prevalence (%)']<=threshold].rename_axis('Ingredient').reset_index(); rare.Ingredient=rare.Ingredient.map(human)
    st.subheader('Less frequently detected ingredients'); table(rare)
    st.caption('Low or zero detection does not establish unmet demand, ingredient absence across the market, or technical feasibility. Keyword matching can miss variants.')

else:
    st.title('Methodology & limitations')
    st.markdown('''**Behind the Bite** is a research prototype for competitive intelligence, developed by Shayanti Minj at UC Berkeley School of Information.

**Data pipeline:** USDA FoodData Central branded food search → category-specific filtering → nutrient extraction → regular-expression ingredient detection → feature vectors → cosine similarity → interactive dashboard.

**Four INFO 206B concepts:** (1) Dictionaries map nutrient IDs to attributes; (2) regular expressions detect ingredient mentions; (3) linear algebra constructs and normalizes feature matrices; (4) vector search using cosine similarity ranks comparable products. Missing nutritional values are median-imputed only for similarity calculations. Nutritional features are min-max normalized and feature groups are scaled by the square root of their dimensions.

**Limitations:** Search samples are not representative of the market. Historical records and flavor or package variants may remain. Ingredient flags are keyword detections, not ingredient quantities. Similarity is not validated against expert relevance judgments. Scores are category-specific and should not be compared across categories. The application uses precomputed vector similarity, not a generative AI model. For protein shakes, the notebook uses a saved USDA JSON snapshot for reproducibility. Formulation hypotheses require experimental and consumer validation.''')
    st.write(basis); st.write('Data source: https://fdc.nal.usda.gov/')
    st.write('INFO 206B final project: ready-to-drink protein shakes. Plant-based burgers demonstrate the earlier application of the same methodology.')
st.divider(); st.caption('Behind the Bite · Research prototype · USDA FoodData Central · UC Berkeley School of Information')
