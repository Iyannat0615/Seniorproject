import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from scipy.optimize import minimize
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

BG='#101827'; PANEL='#1e293b'; TEXT='#e2e8f0'; BLUE='#60a5fa'
root=tk.Tk(); root.title('Portfolio Optimizer | Risk & Return'); root.geometry('1200x850'); root.configure(bg=BG)
style=ttk.Style(); style.theme_use('clam'); style.configure('TFrame',background=BG); style.configure('TLabel',background=BG,foreground=TEXT,font=('Segoe UI',11)); style.configure('TButton',font=('Segoe UI',11),padding=7); style.configure('Treeview',rowheight=28,font=('Segoe UI',10)); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'))
shell=ttk.Frame(root); shell.pack(fill='both',expand=True)
page=tk.Canvas(shell,bg=BG,highlightthickness=0); page.pack(side='left',fill='both',expand=True)
scroll=ttk.Scrollbar(shell,orient='vertical',command=page.yview); scroll.pack(side='right',fill='y'); page.configure(yscrollcommand=scroll.set)
outer=ttk.Frame(page,padding=18); window=page.create_window((0,0),window=outer,anchor='nw')
outer.bind('<Configure>',lambda e:page.configure(scrollregion=page.bbox('all')))
page.bind('<Configure>',lambda e:page.itemconfigure(window,width=e.width))
style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=TEXT)
style.configure('Treeview.Heading',background='#334155',foreground=TEXT)
style.configure('TEntry',fieldbackground=PANEL,foreground=TEXT,insertcolor=TEXT)
style.configure('TButton',background='#334155',foreground=TEXT)
style.map('TButton',background=[('active','#475569')])
ttk.Label(outer,text='Portfolio Optimizer',font=('Segoe UI',26,'bold')).pack(anchor='w'); ttk.Label(outer,text='Maximize expected return • Minimize portfolio risk').pack(anchor='w',pady=(0,12))
setup=ttk.Frame(outer); setup.pack(fill='x')
amount=tk.StringVar(value='1000'); count=tk.StringVar(value='2'); periods=tk.StringVar(value='5'); lam=tk.DoubleVar(value=20)
for j,(label,var) in enumerate([('Investment ($)',amount),('Assets (2–15)',count),('Periods (2–100)',periods)]):
    ttk.Label(setup,text=label).grid(row=0,column=j,padx=8,sticky='w'); ttk.Entry(setup,textvariable=var,width=18).grid(row=1,column=j,padx=8)
area=ttk.Frame(outer); area.pack(fill='x',pady=10)
canvas=tk.Canvas(area,bg=BG,highlightthickness=0,height=185); canvas.pack(side='left',fill='both',expand=True)
ys=ttk.Scrollbar(area,orient='vertical',command=canvas.yview); ys.pack(side='right',fill='y'); canvas.configure(yscrollcommand=ys.set)
xs=ttk.Scrollbar(outer,orient='horizontal',command=canvas.xview); xs.pack(fill='x'); canvas.configure(xscrollcommand=xs.set)
grid=ttk.Frame(canvas); canvas.create_window((0,0),window=grid,anchor='nw'); grid.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
names=[]; entries=[]
def build(example=False):
    try:
        n=int(count.get()); m=int(periods.get()); assert 2<=n<=15 and 2<=m<=100
    except (ValueError,AssertionError): messagebox.showerror('Input','Use 2–15 assets and 2–100 periods.'); return
    if not example and any(e.get().strip() for row in entries for e in row):
        if not messagebox.askyesno('Replace input table','Creating a new table clears current returns. Continue?'): return
    for child in grid.winfo_children(): child.destroy()
    names.clear(); entries.clear()
    ttk.Label(grid,text='Period / Asset').grid(row=0,column=0,padx=5)
    for i in range(n):
        e=ttk.Entry(grid,width=13); e.grid(row=0,column=i+1,padx=3,pady=3); e.insert(0,f'Asset {i+1}'); names.append(e); entries.append([])
    for j in range(m):
        ttk.Label(grid,text=f'Period {j+1} (%)').grid(row=j+1,column=0,padx=5,sticky='w')
        for i in range(n):
            e=ttk.Entry(grid,width=13); e.grid(row=j+1,column=i+1,padx=3,pady=2); entries[i].append(e)
            if example: e.insert(0,str([[12,4,16,8,10],[4,8,6,10,2]][i][j]))
    if example:
        for e,s in zip(names,['Asset A','Asset B']): e.delete(0,'end'); e.insert(0,s)
    status.set('Enter matching returns for every asset, then click Optimize portfolio. The demo button replaces your data.')
def load():
    if any(e.get().strip() for row in entries for e in row):
        if not messagebox.askyesno('Load example','Replace your current data with the two-asset research example?'): return
    amount.set('1000'); count.set('2'); periods.set('5'); lam.set(20); lambda_label.configure(text='20.0'); build(True); calculate()
ttk.Button(setup,text='Create input table',command=build).grid(row=1,column=3,padx=8)
ttk.Button(setup,text='Load 2-asset demo',command=load).grid(row=1,column=4,padx=8)
controls=ttk.Frame(outer); controls.pack(fill='x',pady=8)
ttk.Label(controls,text='Risk emphasis (λ):').pack(side='left'); ttk.Scale(controls,from_=1,to=100,variable=lam,command=lambda v:lambda_label.configure(text=f'{float(v):.1f}')).pack(side='left',fill='x',expand=True,padx=10); lambda_label=ttk.Label(controls,text='20.0'); lambda_label.pack(side='left'); ttk.Button(controls,text='Optimize portfolio',command=lambda:calculate()).pack(side='right',padx=10)
note=tk.Label(outer,bg=PANEL,fg=TEXT,justify='left',anchor='w',padx=12,pady=10,wraplength=1050,font=('Segoe UI',10),text='Understanding risk emphasis (λ)\nChoose a value from 1 to 100. Lower values favor expected return; higher values penalize variance more strongly. The default of 20 matches the research example, not a universal optimum. Lambda is not a risk percentage. Its effect depends on the historical data and return units. After changing the slider, click Optimize portfolio to update the results and graphs.')
note.pack(fill='x',pady=(0,8))
note.bind('<Configure>',lambda e:note.configure(wraplength=max(200,e.width-24)))
status=tk.StringVar(); ttk.Label(outer,textvariable=status,wraplength=1100).pack(anchor='w')
cards=ttk.Frame(outer); cards.pack(fill='x',pady=12)
metrics=[]
for i,title in enumerate(['Maximum expected return','Minimum possible risk','Balanced expected return','Balanced portfolio risk','Expected gain / loss','Expected final value']):
    cards.columnconfigure(i%3,weight=1)
    panel=tk.Frame(cards,bg=PANEL,padx=15,pady=12); panel.grid(row=i//3,column=i%3,sticky='nsew',padx=4,pady=4)
    tk.Label(panel,text=title,bg=PANEL,fg=TEXT,font=('Segoe UI',11)).pack(anchor='w')
    metric=tk.Label(panel,text='—',bg=PANEL,fg=BLUE if i in (1,3,5) else '#4ade80',font=('Segoe UI',23,'bold')); metric.pack(anchor='w'); metrics.append(metric)
summary=ttk.Label(outer,text='Strategy comparison',font=('Segoe UI',16,'bold'),foreground=BLUE); summary.pack(anchor='w',pady=8)
columns=('strategy','return','risk','profit'); table=ttk.Treeview(outer,columns=columns,show='headings',height=3); table.pack(fill='x')
for c,t in zip(columns,['Strategy','Expected return','Risk (SD)','Expected gain/loss']): table.heading(c,text=t); table.column(c,width=180,anchor='center')
allocation=ttk.Treeview(outer,columns=('asset','weight','dollars'),show='headings',height=15); allocation.pack(fill='x',pady=8)
for c,t in zip(('asset','weight','dollars'),('Optimized allocation','Weight','Amount ($)')): allocation.heading(c,text=t); allocation.column(c,width=180,anchor='center')
fig=Figure(figsize=(10,5.5),facecolor=BG); ax=fig.add_subplot(121); pie=fig.add_subplot(122); plot=FigureCanvasTkAgg(fig,master=outer); plot.get_tk_widget().pack(fill='both',expand=True)
sensitivity=Figure(figsize=(10,4),facecolor=BG)
sax=sensitivity.add_subplot(111)
splot=FigureCanvasTkAgg(sensitivity,master=outer)
splot.get_tk_widget().pack(fill='x',pady=8)
ttk.Label(outer,text='This chart shows the optimized expected return and standard deviation as lambda changes. Higher lambda cannot increase optimal variance, but may sacrifice expected return. The dashed line marks the selected lambda. All values are estimated per historical period.',wraplength=1000).pack(anchor='w',pady=(0,12))
def optimize(r,Q,l):
    n=len(r); start=np.ones(n)/n
    def solve(f,g):
        res=minimize(f,start,jac=g,method='SLSQP',bounds=[(0,1)]*n,constraints={'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(n)},options={'ftol':1e-12,'maxiter':2000})
        if not res.success: raise RuntimeError(res.message)
        w=np.clip(res.x,0,1); return w/w.sum()
    maximum=np.zeros(n); maximum[np.argmax(r)]=1
    minimum=solve(lambda w:w@Q@w,lambda w:2*Q@w)
    balanced=solve(lambda w:-r@w+l*(w@Q@w),lambda w:-r+2*l*Q@w)
    return maximum,minimum,balanced

def sensitivity_data(r,Q,l):
    levels=np.unique(np.r_[np.arange(1,101,2),100,l])
    ws=np.array([optimize(r,Q,float(x))[2] for x in levels])
    return levels,100*(ws@r),100*np.sqrt(np.maximum(0,np.einsum('ij,jk,ik->i',ws,Q,ws)))

def calculate():
    try:
        cash=float(amount.get()); data=np.array([[float(e.get())/100 for e in row] for row in entries]); l=lam.get()
        if not np.isfinite(cash) or cash<=0 or not np.all(np.isfinite(data)) or np.any(data < -1): raise ValueError('Enter positive investment and valid returns (at least -100%).')
        if data.shape!=(int(count.get()),int(periods.get())): raise ValueError('Create the input table after changing asset or period counts.')
        r=data.mean(axis=1); Q=np.cov(data,bias=True); weights=optimize(r,Q,l)
        levels, curve_return, curve_risk=sensitivity_data(r,Q,l)
        labels=[e.get().strip() or f'Asset {i+1}' for i,e in enumerate(names)]
        risk=lambda w:np.sqrt(max(0,w@Q@w)); titles=['Maximum return','Minimum risk','Balanced optimization']
        for tree in (table,allocation):
            for item in tree.get_children(): tree.delete(item)
        for title,w in zip(titles,weights): table.insert('','end',values=(title,f'{r@w:.2%}',f'{risk(w):.2%}',f'${cash*(r@w):,.2f}'))
        w=weights[2]
        for widget,value in zip(metrics,[f'{r@weights[0]:.2%}',f'{risk(weights[1]):.2%}',f'{r@w:.2%}',f'{risk(w):.2%}',f'${cash*(r@w):,.2f}',f'${cash*(1+r@w):,.2f}']): widget.configure(text=value)
        summary.configure(text='Strategy comparison • all three objectives')
        for name,v in zip(labels,w): allocation.insert('','end',values=(name,f'{v:.2%}',f'{cash*v:,.2f}'))
        ax.clear(); pie.clear(); samples=np.random.default_rng(42).dirichlet(np.ones(len(r)),3000); sd=np.sqrt(np.maximum(0,np.einsum('ij,jk,ik->i',samples,Q,samples)))
        ax.scatter(sd*100,samples@r*100,s=5,alpha=.25,color=BLUE)
        for i,name in enumerate(labels):
            x=100*np.sqrt(max(0,Q[i,i])); y=100*r[i]
            ax.scatter(x,y,marker='o',s=28,color=TEXT); ax.annotate(name,(x,y),xytext=(4,4),textcoords='offset points',fontsize=7,color=TEXT)
        for title,v,c in zip(titles,weights,['#f87171','#fbbf24','#4ade80']): ax.scatter(risk(v)*100,r@v*100,s=100,marker='*',label=title,color=c)
        ax.set(xlabel='Risk (SD %)',ylabel='Expected return (%)',title='Risk and return'); ax.legend(fontsize=7); ax.set_facecolor(PANEL); ax.tick_params(colors=TEXT); ax.xaxis.label.set_color(TEXT); ax.yaxis.label.set_color(TEXT); ax.title.set_color(TEXT)
        colors=__import__('matplotlib').colormaps['tab20'](np.linspace(0,1,len(w))) if hasattr(__import__('matplotlib'),'colormaps') else __import__('matplotlib.cm',fromlist=['get_cmap']).get_cmap('tab20')(np.linspace(0,1,len(w)))
        wedges,_=pie.pie(w,colors=colors,wedgeprops={'width':.45})
        pie.legend(wedges,[f'{name}: {v:.2%}' for name,v in zip(labels,w)],loc='center left',bbox_to_anchor=(.95,.5),fontsize=7,facecolor=PANEL,labelcolor=TEXT)
        pie.set_title('Balanced allocation (all assets listed)',color=TEXT); fig.tight_layout(); plot.draw()
        sax.clear(); sax.set_facecolor(PANEL)
        sax.plot(levels,curve_return,color=BLUE,label='Expected return',linewidth=2)
        sax.plot(levels,curve_risk,color='#4ade80',label='Portfolio risk (SD)',linewidth=2)
        sax.axvline(l,color='#fbbf24',linestyle='--',label=f'Selected λ = {l:.1f}')
        sax.scatter([l,l],[100*(r@w),100*risk(w)],color=[BLUE,'#4ade80'],zorder=5)
        sax.set(xlabel='Risk emphasis (λ)',ylabel='Percent per period',title='Impact of risk emphasis on portfolio performance')
        sax.tick_params(colors=TEXT); sax.xaxis.label.set_color(TEXT); sax.yaxis.label.set_color(TEXT); sax.title.set_color(TEXT)
        sax.grid(alpha=.15); sax.legend(facecolor=PANEL,labelcolor=TEXT); sensitivity.tight_layout(); splot.draw()
        status.set(f'Calculated with λ = {l:.1f}. Estimates are per period; future returns are not guaranteed. Graph shows sampled portfolios and individual assets. Zero-weight assets appear in the allocation legend but have no slice.')
    except (ValueError,RuntimeError) as e: messagebox.showerror('Unable to optimize',str(e))
build(); root.mainloop()
