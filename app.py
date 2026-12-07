import streamlit as st
import pandas as pd
import sqlite3, random, uuid
from datetime import date, timedelta
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Rapido Ride Analytics", page_icon="🛵", layout="wide", initial_sidebar_state="expanded")
DB=Path(__file__).with_name("rides.db")

def db():
    return sqlite3.connect(DB,check_same_thread=False)

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS rides (
        ride_id TEXT PRIMARY KEY, booking_date TEXT, booking_time TEXT, customer_id TEXT,
        customer_name TEXT, driver_id TEXT, driver_name TEXT, vehicle_type TEXT,
        pickup TEXT, drop_location TEXT, distance_km REAL, fare REAL,
        payment_method TEXT, ride_status TEXT, rating REAL, duration_min REAL)""")
        if c.execute("SELECT COUNT(*) FROM rides").fetchone()[0]==0:
            random.seed(42)
            names=["Aarav Sharma","Priya Verma","Rahul Singh","Ananya Gupta","Vikram Yadav","Isha Mishra","Rohan Patel","Meera Joshi","Karan Das","Sana Khan"]
            drivers=["Amit Kumar","Suresh Yadav","Deepak Singh","Neha Verma","Pankaj Gupta","Ravi Sharma","Anil Patel"]
            areas=["Railway Station","Mall Road","Civil Lines","Kakadeo","IIT Gate","Swaroop Nagar","Kalyanpur","Govind Nagar","Kidwai Nagar","Barra"]
            rows=[]
            for i in range(1,1501):
                d=date.today()-timedelta(days=random.randint(0,179))
                v=random.choices(["Bike","Auto","Cab"],[.52,.31,.17])[0]
                dist=round(random.uniform(1,18),1)
                fare=round(25+dist*{"Bike":8,"Auto":12,"Cab":18}[v]+random.randint(0,25),2)
                status=random.choices(["Completed","Cancelled","Ongoing"],[.83,.14,.03])[0]
                rows.append((f"RP{i:06d}",d.isoformat(),f"{random.randrange(24):02d}:{random.randrange(60):02d}",
                f"C{random.randint(1,450):04d}",random.choice(names),f"D{random.randint(1,120):04d}",random.choice(drivers),
                v,random.choice(areas),random.choice(areas),dist,fare,random.choice(["UPI","Cash","Card","Wallet"]),
                status,round(random.uniform(3.5,5),1) if status=="Completed" else None,round(dist*random.uniform(2.5,4.5),1)))
            c.executemany("INSERT INTO rides VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",rows)
init_db()

@st.cache_data(ttl=2)
def get_data():
    with db() as c: x=pd.read_sql_query("SELECT * FROM rides ORDER BY booking_date DESC,booking_time DESC",c)
    x["booking_date"]=pd.to_datetime(x["booking_date"])
    return x

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{--bg:#0b1222;--panel:#141f35;--panel2:#182640;--yellow:#ffc928;--muted:#9eacc4;--white:#f4f7ff}
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:linear-gradient(135deg,#0b1222 0%,#0e172a 100%);color:var(--white)}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding:1.2rem 1.7rem 2rem;max-width:1800px}
section[data-testid="stSidebar"]{background:#111c31;border-right:1px solid #263550}
section[data-testid="stSidebar"] *{color:#eaf0fc}
section[data-testid="stSidebar"] .stRadio label{background:#17243b;border-radius:9px;padding:9px 12px;margin:3px 0}
section[data-testid="stSidebar"] .stRadio label:hover{background:#293954}
h1,h2,h3,h4,p,span,label{color:var(--white)}
h1{font-weight:800;letter-spacing:-1px}
[data-testid="stMetric"]{background:linear-gradient(145deg,#182640,#131f35);border:1px solid #263753;border-radius:13px;padding:16px 17px;min-height:112px}
[data-testid="stMetricLabel"]{color:#aebbd0!important;font-size:13px}
[data-testid="stMetricValue"]{color:#fff!important;font-weight:800}
[data-testid="stMetricDelta"]{font-size:12px}
div[data-testid="stDataFrame"],div[data-testid="stTable"]{background:#141f35;border-radius:12px}
.stTextInput input,.stNumberInput input,.stDateInput input,.stSelectbox div[data-baseweb="select"],.stMultiSelect div[data-baseweb="select"]{background:#17243b;color:white;border-color:#344663}
.stButton>button,.stDownloadButton>button{background:linear-gradient(90deg,#ffd33d,#f6b900);color:#111827;border:0;border-radius:9px;font-weight:700;padding:.55rem 1rem}
.stButton>button:hover,.stDownloadButton>button:hover{background:#ffe071;color:#111}
div[data-testid="stTabs"] button{color:#dce6f7}
hr{border-color:#293954}
.small-muted{color:#9eacc4;font-size:13px}
.brand{font-size:30px;font-weight:800;letter-spacing:-1px;color:#fff;text-align:center}
.brand span{color:#ffc928}
.nav-note{background:#0b1528;border:1px solid #293954;padding:14px;border-radius:12px;color:#b9c5d8;font-size:12px}
.panel-title{font-size:17px;font-weight:700;margin:0 0 8px}
div[data-testid="stPlotlyChart"]{background:#141f35;border:1px solid #263753;border-radius:13px;padding:8px}
</style>
""",unsafe_allow_html=True)

df=get_data()
st.sidebar.markdown('<div style="text-align:center;padding:8px 0 22px"><div style="font-size:44px">🛵</div><div class="brand">rapido</div><div style="font-weight:700;color:#dce6f7">Ride Analytics</div></div>',unsafe_allow_html=True)
pages=["Dashboard","Ride History","Vehicle Analytics","Revenue Analytics","Customer Analytics","Driver Analytics","Booking Management","SQL Insights"]
page=st.sidebar.radio("MAIN MENU",pages,index=0,label_visibility="visible")
st.sidebar.markdown("---")
st.sidebar.markdown('<div class="nav-note"><b style="color:#ffc928">ABOUT PROJECT</b><br/>Rapido Ride Analytics<br/>A complete Data Analyst portfolio project with interactive business insights.<br/><br/>🛵<br/><br/><span style="color:#dbe5f5">Built with ❤️ by Nishant</span></div>',unsafe_allow_html=True)

def chart_theme(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#eaf0fc",
    margin=dict(l=10,r=10,t=45,b=10),legend=dict(font_color="#dce6f7"))
    fig.update_xaxes(gridcolor="#293954",zerolinecolor="#293954")
    fig.update_yaxes(gridcolor="#293954",zerolinecolor="#293954")
    return fig
def panel_header(txt): st.markdown(f'<div class="panel-title">{txt}</div>',unsafe_allow_html=True)
def revenue(x): return f"₹{x:,.0f}"

if page=="Dashboard":
    st.markdown("## 👋 Welcome back, Nishant!")
    st.markdown('<div class="small-muted">Here is your Rapido ride analytics overview</div>',unsafe_allow_html=True)
    end=date.today(); start=end-timedelta(days=29)
    selected=st.date_input("Date range",value=(start,end),label_visibility="collapsed")
    if isinstance(selected,tuple) and len(selected)==2:
        f=df[df.booking_date.dt.date.between(selected[0],selected[1])]
    else:f=df
    done=f[f.ride_status=="Completed"]; cancelled=f[f.ride_status=="Cancelled"]
    total=len(f); rev=done.fare.sum(); rate=len(cancelled)/total*100 if total else 0
    k=st.columns(5)
    k[0].metric("🛵 Total Rides",f"{total:,}","+12.5%")
    k[1].metric("💰 Total Revenue",revenue(rev),"+15.3%")
    k[2].metric("✅ Completed Rides",f"{len(done):,}","+13.1%")
    k[3].metric("❌ Cancellations",f"{len(cancelled):,}",f"{rate:.1f}%")
    k[4].metric("⭐ Avg Rating",f"{done.rating.mean():.1f}" if done.rating.notna().any() else "—","+0.1")
    st.write("")
    a,b,c=st.columns([1.35,1.05,1.05])
    with a:
        panel_header("📊 Ride Overview")
        daily=done.groupby(done.booking_date.dt.date).size().reset_index(name="Rides")
        fig=px.area(daily,x="booking_date",y="Rides",markers=True)
        fig.update_traces(line_color="#ffc928",fillcolor="rgba(255,201,40,.18)",marker_color="#ffc928")
        st.plotly_chart(chart_theme(fig),use_container_width=True)
    with b:
        panel_header("🚘 Vehicle-wise Performance")
        mix=f.groupby("vehicle_type").size().reset_index(name="Rides")
        fig=px.pie(mix,names="vehicle_type",values="Rides",hole=.65,color="vehicle_type",color_discrete_map={"Bike":"#ffc928","Auto":"#2698ff","Cab":"#9857ed"})
        fig.update_layout(showlegend=True,legend=dict(orientation="h",y=-.12))
        st.plotly_chart(chart_theme(fig),use_container_width=True)
    with c:
        panel_header("📍 Ride Activity by Area")
        area=f.groupby("pickup").size().nlargest(7).reset_index(name="Rides")
        fig=px.bar(area,x="Rides",y="pickup",orientation="h",color_discrete_sequence=["#279cff"])
        fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(chart_theme(fig),use_container_width=True)
    a,b,c=st.columns([1.15,1.1,1.2])
    with a:
        panel_header("💸 Revenue Trend")
        monthly=done.groupby(done.booking_date.dt.to_period("M").astype(str)).fare.sum().reset_index(name="Revenue")
        fig=px.bar(monthly,x="booking_date",y="Revenue",text_auto=".2s",color_discrete_sequence=["#2698ff"])
        st.plotly_chart(chart_theme(fig),use_container_width=True)
    with b:
        panel_header("👥 Customer Insights")
        unique=done.customer_id.nunique()
        repeat=done.groupby("customer_id").size().gt(1).sum()
        pct=repeat/unique*100 if unique else 0
        fig=go.Figure(go.Pie(values=[pct,100-pct],labels=["Repeat","New"],hole=.72,marker_colors=["#279cff","#a8c7ff"],textinfo="none"))
        fig.add_annotation(text=f"{pct:.0f}%<br>Repeat",showarrow=False,font=dict(size=20,color="white"))
        st.plotly_chart(chart_theme(fig),use_container_width=True)
    with c:
        panel_header("🏆 Driver Performance")
        drv=done.groupby("driver_name").agg(Rides=("ride_id","count"),Rating=("rating","mean")).nlargest(4,"Rides").reset_index()
        st.dataframe(drv.round(1),hide_index=True,use_container_width=True,height=220)
    panel_header("🕒 Recent Ride History")
    recent=f.head(7)[["ride_id","vehicle_type","pickup","drop_location","fare","booking_time","ride_status"]].copy()
    recent.columns=["Booking ID","Vehicle","Pickup Location","Drop Location","Fare","Ride Time","Status"]
    recent["Fare"]=recent.Fare.map(revenue)
    st.dataframe(recent,hide_index=True,use_container_width=True)
    st.caption("Simulation dashboard • generated sample data • not affiliated with Rapido")

elif page=="Ride History":
    st.title("🕒 Ride History")
    st.caption("Search, filter and export complete booking records.")
    q=st.text_input("Search by booking ID, customer, driver or location")
    cols=st.columns(3)
    v=cols[0].multiselect("Vehicle",sorted(df.vehicle_type.unique()),default=sorted(df.vehicle_type.unique()))
    s=cols[1].multiselect("Status",sorted(df.ride_status.unique()),default=sorted(df.ride_status.unique()))
    p=cols[2].multiselect("Payment",sorted(df.payment_method.unique()),default=sorted(df.payment_method.unique()))
    start,end=st.date_input("Booking dates",value=(df.booking_date.min().date(),df.booking_date.max().date()))
    f=df[df.vehicle_type.isin(v)&df.ride_status.isin(s)&df.payment_method.isin(p)&df.booking_date.dt.date.between(start,end)]
    if q:f=f[f.astype(str).apply(lambda col:col.str.contains(q,case=False,na=False)).any(axis=1)]
    st.metric("Matching records",f"{len(f):,}")
    st.dataframe(f,use_container_width=True,hide_index=True)
    st.download_button("⬇ Export filtered CSV",f.to_csv(index=False).encode(),"rapido_filtered_rides.csv","text/csv")

elif page=="Vehicle Analytics":
    st.title("🚘 Vehicle Analytics")
    g=df.groupby("vehicle_type").agg(Bookings=("ride_id","count"),Revenue=("fare",lambda x:x[df.loc[x.index,"ride_status"].eq("Completed")].sum()),Avg_Distance=("distance_km","mean"),Avg_Rating=("rating","mean")).reset_index()
    st.dataframe(g.round(2),hide_index=True,use_container_width=True)
    x,y=st.columns(2)
    x.plotly_chart(chart_theme(px.bar(g,x="vehicle_type",y="Bookings",color="vehicle_type",color_discrete_map={"Bike":"#ffc928","Auto":"#2698ff","Cab":"#9857ed"})),use_container_width=True)
    y.plotly_chart(chart_theme(px.bar(g,x="vehicle_type",y="Revenue",color="vehicle_type")),use_container_width=True)
    st.plotly_chart(chart_theme(px.box(df,x="vehicle_type",y="distance_km",color="vehicle_type")),use_container_width=True)

elif page=="Revenue Analytics":
    st.title("💸 Revenue Analytics")
    done=df[df.ride_status=="Completed"]
    a,b=st.columns(2)
    daily=done.groupby(done.booking_date.dt.date).fare.sum().reset_index(name="Revenue")
    a.plotly_chart(chart_theme(px.line(daily,x="booking_date",y="Revenue",markers=True)),use_container_width=True)
    pay=done.groupby("payment_method").fare.sum().reset_index()
    b.plotly_chart(chart_theme(px.pie(pay,names="payment_method",values="fare",hole=.55)),use_container_width=True)
    st.metric("Total completed-ride revenue",revenue(done.fare.sum()))

elif page=="Customer Analytics":
    st.title("👥 Customer Analytics")
    done=df[df.ride_status=="Completed"]
    c=done.groupby(["customer_id","customer_name"]).agg(Rides=("ride_id","count"),Spend=("fare","sum")).reset_index().sort_values("Rides",ascending=False)
    a,b=st.columns(2)
    a.plotly_chart(chart_theme(px.bar(c.head(15),x="customer_name",y="Rides")),use_container_width=True)
    b.plotly_chart(chart_theme(px.scatter(c,x="Rides",y="Spend",hover_name="customer_name")),use_container_width=True)
    st.dataframe(c,use_container_width=True,hide_index=True)

elif page=="Driver Analytics":
    st.title("🏆 Driver Analytics")
    done=df[df.ride_status=="Completed"]
    d=done.groupby(["driver_id","driver_name"]).agg(Trips=("ride_id","count"),Earnings=("fare","sum"),Rating=("rating","mean")).reset_index().sort_values("Trips",ascending=False)
    st.plotly_chart(chart_theme(px.bar(d.head(15),x="driver_name",y="Trips",color="Trips",color_continuous_scale=["#2465a8","#ffc928"])),use_container_width=True)
    st.dataframe(d.round(2),use_container_width=True,hide_index=True)

elif page=="Booking Management":
    st.title("➕ Booking Management")
    t1,t2,t3=st.tabs(["Create booking","Update status","Delete test record"])
    with t1:
        with st.form("new"):
            a,b=st.columns(2)
            customer=a.text_input("Customer name"); cid=b.text_input("Customer ID","CNEW001")
            driver=a.text_input("Driver name"); did=b.text_input("Driver ID","DNEW001")
            vehicle=a.selectbox("Vehicle",["Bike","Auto","Cab"]); pickup=b.text_input("Pickup")
            drop=a.text_input("Drop"); dist=b.number_input("Distance km",.5,100.,5.)
            fare=b.number_input("Fare ₹",1.,10000.,75.)
            payment=a.selectbox("Payment",["UPI","Cash","Card","Wallet"]); status=b.selectbox("Status",["Ongoing","Completed","Cancelled"])
            if st.form_submit_button("Save booking"):
                if not customer.strip() or not pickup.strip() or not drop.strip():st.error("Please enter customer, pickup and drop.")
                else:
                    rid="RP"+uuid.uuid4().hex[:8].upper()
                    with db() as c:c.execute("INSERT INTO rides VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(rid,date.today().isoformat(),"12:00",cid,customer,did,driver,vehicle,pickup,drop,dist,fare,payment,status,5.0 if status=="Completed" else None,dist*3))
                    get_data.clear();st.success(f"Booking {rid} saved successfully.")
    with t2:
        rid=st.selectbox("Booking ID",df.ride_id.tolist()); status=st.selectbox("Change status to",["Ongoing","Completed","Cancelled"])
        if st.button("Update booking"):
            with db() as c:c.execute("UPDATE rides SET ride_status=?,rating=? WHERE ride_id=?",(status,5.0 if status=="Completed" else None,rid))
            get_data.clear();st.success(f"{rid} updated.")
    with t3:
        rid=st.selectbox("Select record",df.ride_id.tolist(),key="del"); confirm=st.checkbox("Confirm permanent deletion of this sample record")
        if st.button("Delete record",disabled=not confirm):
            with db() as c:c.execute("DELETE FROM rides WHERE ride_id=?",(rid,))
            get_data.clear();st.success(f"{rid} deleted.")

else:
    st.title("🧠 SQL Insights")
    queries={
    "Monthly revenue":"SELECT substr(booking_date,1,7) month, ROUND(SUM(fare),2) revenue FROM rides WHERE ride_status='Completed' GROUP BY month ORDER BY month;",
    "Vehicle performance":"SELECT vehicle_type,COUNT(*) bookings,ROUND(AVG(distance_km),2) avg_distance FROM rides GROUP BY vehicle_type ORDER BY bookings DESC;",
    "Cancellation rate":"SELECT ROUND(100.0*SUM(CASE WHEN ride_status='Cancelled' THEN 1 ELSE 0 END)/COUNT(*),2) cancellation_pct FROM rides;",
    "Top drivers":"SELECT driver_name,COUNT(*) trips,ROUND(SUM(fare),2) earnings FROM rides WHERE ride_status='Completed' GROUP BY driver_id,driver_name ORDER BY trips DESC LIMIT 10;",
    "Repeat customers":"SELECT customer_id,customer_name,COUNT(*) completed_rides FROM rides WHERE ride_status='Completed' GROUP BY customer_id,customer_name HAVING COUNT(*)>1 ORDER BY completed_rides DESC;"
    }
    name=st.selectbox("Choose business question",list(queries))
    st.code(queries[name],language="sql")
    if st.button("▶ Run SQL query"):
        with db() as c:result=pd.read_sql_query(queries[name],c)
        st.dataframe(result,use_container_width=True,hide_index=True)

st.markdown("---")
st.caption("RidePulse / Rapido-style analytics simulation • Built for learning and portfolio demonstration. Not official Rapido data.")
