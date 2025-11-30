import streamlit as st
import pandas as pd
import numpy as np
import requests
import pydeck as pdk
from datetime import date, timedelta, datetime

try:
    import joblib
except ImportError:
    joblib = None

st.set_page_config(
    page_title="Kansas Drought & Frost Early Warning and Yield Forecasting Dashboard",
    layout="wide"
)

OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/era5"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

KANSAS_COUNTIES = {
    "Cheyenne": {"lat": 39.7836, "lon": -101.6457},
    "Sherman": {"lat": 39.3500, "lon": -101.7170},
    "Wallace": {"lat": 38.9100, "lon": -101.7690},
    "Rawlins": {"lat": 39.7847, "lon": -101.0571},
    "Thomas": {"lat": 39.3639, "lon": -101.0726},
    "Logan": {"lat": 38.9130, "lon": -101.1050},
    "Decatur": {"lat": 39.7850, "lon": -100.4560},
    "Sheridan": {"lat": 39.3525, "lon": -100.4390},
    "Gove": {"lat": 38.9160, "lon": -100.4820},
    "Norton": {"lat": 39.7850, "lon": -99.9060},
    "Graham": {"lat": 39.3510, "lon": -99.8880},
    "Trego": {"lat": 38.9140, "lon": -99.8860},
    "Phillips": {"lat": 39.7840, "lon": -99.3220},
    "Rooks": {"lat": 39.3510, "lon": -99.3230},
    "Ellis": {"lat": 38.9150, "lon": -99.3220},
    "Smith": {"lat": 39.7850, "lon": -98.7850},
    "Osborne": {"lat": 39.3510, "lon": -98.6940},
    "Russell": {"lat": 38.9140, "lon": -98.7640},
    "Jewell": {"lat": 39.7850, "lon": -98.2170},
    "Mitchell": {"lat": 39.3850, "lon": -98.2100},
    "Lincoln": {"lat": 39.0400, "lon": -98.1500},
    "Republic": {"lat": 39.8230, "lon": -97.6500},
    "Cloud": {"lat": 39.4820, "lon": -97.6500},
    "Ottawa": {"lat": 39.1300, "lon": -97.6510},
    "Washington": {"lat": 39.8280, "lon": -97.0530},
    "Clay": {"lat": 39.3500, "lon": -97.1520},
    "Riley": {"lat": 39.3210, "lon": -96.7350},
    "Marshall": {"lat": 39.7840, "lon": -96.5250},
    "Pottawatomie": {"lat": 39.3940, "lon": -96.3220},
    "Nemaha": {"lat": 39.7830, "lon": -96.0600},
    "Brown": {"lat": 39.8280, "lon": -95.5520},
    "Doniphan": {"lat": 39.7830, "lon": -95.1370},
    "Atchison": {"lat": 39.5620, "lon": -95.1270},
    "Leavenworth": {"lat": 39.3100, "lon": -94.9250},
    "Wyandotte": {"lat": 39.1160, "lon": -94.7630},
    "Johnson": {"lat": 38.8830, "lon": -94.8230},
    "Douglas": {"lat": 38.8870, "lon": -95.2920},
    "Shawnee": {"lat": 39.0460, "lon": -95.7630},
    "Jackson": {"lat": 39.4510, "lon": -95.8010},
    "Jefferson": {"lat": 39.2420, "lon": -95.3810},
    "Wabaunsee": {"lat": 38.9590, "lon": -96.1710},
    "Geary": {"lat": 39.0160, "lon": -96.8310},
    "Morris": {"lat": 38.7000, "lon": -96.6470},
    "Lyon": {"lat": 38.4570, "lon": -96.1520},
    "Osage": {"lat": 38.6500, "lon": -95.7270},
    "Franklin": {"lat": 38.5410, "lon": -95.2690},
    "Miami": {"lat": 38.5670, "lon": -94.8220},
    "Harvey": {"lat": 38.0410, "lon": -97.3610},
    "Marion": {"lat": 38.3460, "lon": -97.0760},
    "McPherson": {"lat": 38.3840, "lon": -97.6480},
    "Saline": {"lat": 38.8400, "lon": -97.6110},
    "Dickinson": {"lat": 38.8640, "lon": -97.2110},
    "Ellsworth": {"lat": 38.7040, "lon": -98.2040},
    "Barton": {"lat": 38.4750, "lon": -98.7640},
    "Rice": {"lat": 38.2700, "lon": -98.2030},
    "Reno": {"lat": 38.0430, "lon": -98.0860},
    "Kingman": {"lat": 37.5580, "lon": -98.1140},
    "Pratt": {"lat": 37.6440, "lon": -98.7370},
    "Stafford": {"lat": 38.0280, "lon": -98.7170},
    "Edwards": {"lat": 37.8920, "lon": -99.3090},
    "Kiowa": {"lat": 37.5550, "lon": -99.2930},
    "Comanche": {"lat": 37.1900, "lon": -99.2960},
    "Clark": {"lat": 37.2330, "lon": -99.8260},
    "Ford": {"lat": 37.7110, "lon": -99.8850},
    "Gray": {"lat": 37.7350, "lon": -100.4380},
    "Meade": {"lat": 37.2870, "lon": -100.3560},
    "Seward": {"lat": 37.1900, "lon": -100.8680},
    "Haskell": {"lat": 37.5580, "lon": -100.8720},
    "Morton": {"lat": 37.1900, "lon": -101.8040},
    "Stevens": {"lat": 37.1920, "lon": -101.3080},
    "Stanton": {"lat": 37.5660, "lon": -101.7910},
    "Grant": {"lat": 37.5660, "lon": -101.3040},
    "Kearny": {"lat": 38.0000, "lon": -101.3260},
    "Hamilton": {"lat": 38.0310, "lon": -101.8190},
    "Finney": {"lat": 37.9390, "lon": -100.8720},
    "Hodgeman": {"lat": 38.0800, "lon": -99.9100},
    "Pawnee": {"lat": 38.1800, "lon": -99.2000},
    "Rush": {"lat": 38.5240, "lon": -99.3170},
    "Ness": {"lat": 38.4800, "lon": -99.9070},
    "Lane": {"lat": 38.4810, "lon": -100.4670},
    "Scott": {"lat": 38.4820, "lon": -100.9110},
    "Greeley": {"lat": 38.4770, "lon": -101.7950},
    "Sedgwick": {"lat": 37.6920, "lon": -97.3170},
    "Butler": {"lat": 37.7700, "lon": -96.8350},
    "Cowley": {"lat": 37.2370, "lon": -96.8390},
    "Sumner": {"lat": 37.2360, "lon": -97.4810},
    "Chase": {"lat": 38.3020, "lon": -96.5920},
    "Greenwood": {"lat": 37.8940, "lon": -96.2330},
    "Elk": {"lat": 37.4510, "lon": -96.2380},
    "Wilson": {"lat": 37.5580, "lon": -95.7420},
    "Montgomery": {"lat": 37.1970, "lon": -95.7410},
    "Labette": {"lat": 37.2230, "lon": -95.2970},
    "Neosho": {"lat": 37.5580, "lon": -95.3120},
    "Allen": {"lat": 37.8870, "lon": -95.3060},
    "Woodson": {"lat": 37.8870, "lon": -95.7480},
    "Coffey": {"lat": 38.2470, "lon": -95.7340},
    "Anderson": {"lat": 38.2050, "lon": -95.2970},
    "Linn": {"lat": 38.1800, "lon": -94.8460},
    "Bourbon": {"lat": 37.8550, "lon": -94.8570},
    "Cherokee": {"lat": 37.1800, "lon": -94.8460},
}

DEFAULT_SOIL = {
    "texture": "loam",
    "FC": 0.30,
    "PWP": 0.10,
    "root_depth_mm": 800,
}

BASE_TEMP_GDD = 10.0

def _safe_request(url: str, params: dict, timeout: int = 20):
    try:
        r = requests.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.warning(f"Online data request failed: {e}. Using fallback data if available.")
        return None

def _ensure_date(d):
    if isinstance(d, datetime):
        return d.date()
    return d

@st.cache_data(show_spinner=False)
def get_soil_from_ssurgo_like(lat, lon):
    try:
        df = pd.read_csv("data/ssurgo_kansas.csv")
        df["dist2"] = (df["lat"] - lat) ** 2 + (df["lon"] - lon) ** 2
        row = df.loc[df["dist2"].idxmin()]
        return {
            "texture": row.get("texture", DEFAULT_SOIL["texture"]),
            "FC": float(row.get("FC", DEFAULT_SOIL["FC"])),
            "PWP": float(row.get("PWP", DEFAULT_SOIL["PWP"])),
            "root_depth_mm": float(row.get("root_depth_mm", DEFAULT_SOIL["root_depth_mm"])),
        }
    except Exception:
        return DEFAULT_SOIL.copy()

@st.cache_data(show_spinner=False)
def get_historical_climate_ks(lat, lon, start_date, end_date):
    start_date = _ensure_date(start_date)
    end_date = _ensure_date(end_date)
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": "precipitation_sum,temperature_2m_max,temperature_2m_min",
        "timezone": "America/Chicago",
    }
    data = _safe_request(OPEN_METEO_ARCHIVE_URL, params)
    if data is not None and "daily" in data:
        d = data["daily"]
        df = pd.DataFrame({
            "date": pd.to_datetime(d["time"]),
            "prcp": d["precipitation_sum"],
            "tmax": d["temperature_2m_max"],
            "tmin": d["temperature_2m_min"],
        })
        return df.set_index("date")
    try:
        df = pd.read_csv("data/climate_fallback.csv", parse_dates=["date"])
        df = df.set_index("date")
        return df.loc[(df.index >= pd.to_datetime(start_date)) & (df.index <= pd.to_datetime(end_date))]
    except Exception as e:
        st.error(f"No climate fallback data found or failed to read: {e}")
        dates = pd.date_range(start_date, end_date)
        df = pd.DataFrame({
            "date": dates,
            "prcp": np.zeros(len(dates)),
            "tmax": np.full(len(dates), 25.0),
            "tmin": np.full(len(dates), 10.0),
        }).set_index("date")
        return df

@st.cache_data(show_spinner=False)
def get_soil_moisture_ks(lat, lon, start_date, end_date, FC=None, PWP=None):
    start_date = _ensure_date(start_date)
    end_date = _ensure_date(end_date)
    soil_par = get_soil_from_ssurgo_like(lat, lon)
    FC_use = FC if FC is not None else soil_par["FC"]
    PWP_use = PWP if PWP is not None else soil_par["PWP"]
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": "soil_moisture_0_7cm,soil_moisture_7_28cm,soil_moisture_28_100cm",
        "timezone": "America/Chicago",
    }
    data = _safe_request(OPEN_METEO_ARCHIVE_URL, params)
    if data is not None and "daily" in data:
        d = data["daily"]
        df = pd.DataFrame({
            "date": pd.to_datetime(d["time"]),
            "sm_0_7": d["soil_moisture_0_7cm"],
            "sm_7_28": d["soil_moisture_7_28cm"],
            "sm_28_100": d["soil_moisture_28_100cm"],
        })
        df["sm_rootzone"] = (df["sm_0_7"] + df["sm_7_28"] + df["sm_28_100"]) / 3.0
        df["sm_pct_FC"] = ((df["sm_rootzone"] - PWP_use) / (FC_use - PWP_use)) * 100
        df["sm_pct_FC"] = df["sm_pct_FC"].clip(lower=0, upper=120)
        return df.set_index("date")
    try:
        df = pd.read_csv("data/soil_moisture_fallback.csv", parse_dates=["date"])
        df = df.set_index("date")
        return df.loc[(df.index >= pd.to_datetime(start_date)) & (df.index <= pd.to_datetime(end_date))]
    except Exception as e:
        st.error(f"No soil moisture fallback data found or failed to read: {e}")
        dates = pd.date_range(start_date, end_date)
        sm = 50 + 10 * np.sin(np.linspace(0, 4 * np.pi, len(dates)))
        df = pd.DataFrame({
            "date": dates,
            "sm_rootzone": sm,
            "sm_pct_FC": sm
        }).set_index("date")
        return df

@st.cache_data(show_spinner=False)
def get_forecast_ks(lat, lon, days_ahead=10):
    today = date.today()
    end = today + timedelta(days=days_ahead)
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": today.isoformat(),
        "end_date": end.isoformat(),
        "daily": "temperature_2m_min",
        "timezone": "America/Chicago",
    }
    data = _safe_request(OPEN_METEO_FORECAST_URL, params)
    if data is not None and "daily" in data:
        d = data["daily"]
        df = pd.DataFrame({
            "date": pd.to_datetime(d["time"]),
            "tmin_fc": d["temperature_2m_min"],
        })
        return df.set_index("date")
    try:
        df = pd.read_csv("data/forecast_fallback.csv", parse_dates=["date"])
        df = df.set_index("date")
        return df.loc[(df.index >= pd.to_datetime(today)) & (df.index <= pd.to_datetime(end))]
    except Exception as e:
        st.error(f"No forecast fallback data found or failed to read: {e}")
        dates = pd.date_range(today, end)
        tmin = np.random.normal(2, 5, len(dates))
        df = pd.DataFrame({"date": dates, "tmin_fc": tmin}).set_index("date")
        return df

@st.cache_data(show_spinner=False)
def get_openet_et_ks(lat, lon, start_date, end_date):
    start_date = _ensure_date(start_date)
    end_date = _ensure_date(end_date)
    try:
        df = pd.read_csv("data/openet_et_ks.csv", parse_dates=["date"])
        df["dist2"] = (df["lat"] - lat) ** 2 + (df["lon"] - lon) ** 2
        nearest = df["dist2"].min()
        df_near = df.loc[df["dist2"] == nearest].copy()
        df_near = df_near[(df_near["date"] >= pd.to_datetime(start_date)) & (df_near["date"] <= pd.to_datetime(end_date))]
        if len(df_near) > 0:
            return df_near.set_index("date")[["et_mm"]]
    except Exception:
        pass
    dates = pd.date_range(start_date, end_date)
    n = len(dates)
    et = 4 + 3 * np.sin(np.linspace(-np.pi / 2, np.pi / 2, n))
    df = pd.DataFrame({"date": dates, "et_mm": et}).set_index("date")
    return df

def get_et_ks(lat, lon, start_date, end_date):
    return get_openet_et_ks(lat, lon, start_date, end_date)

def compute_spi_simple(precip_series, scale_days=30):
    roll = precip_series.rolling(scale_days, min_periods=int(scale_days / 2)).sum()
    spi = (roll - roll.mean()) / (roll.std() + 1e-6)
    return spi

def classify_spi(spi_value: float) -> str:
    if spi_value <= -2.0:
        return "Extreme drought"
    elif spi_value <= -1.5:
        return "Severe drought"
    elif spi_value <= -1.0:
        return "Moderate drought"
    elif spi_value < -0.5:
        return "Mildly dry"
    elif spi_value <= 0.5:
        return "Near normal"
    elif spi_value <= 1.0:
        return "Moderately wet"
    elif spi_value <= 1.5:
        return "Very wet"
    else:
        return "Extremely wet"

def classify_soil_moisture(sm_pct_FC: float) -> str:
    if sm_pct_FC < 30:
        return "Severe deficit"
    elif sm_pct_FC < 50:
        return "Deficit"
    elif sm_pct_FC < 80:
        return "Optimal"
    elif sm_pct_FC < 110:
        return "Wet"
    else:
        return "Saturated"

def classify_frost_risk(tmin: float) -> str:
    if tmin > 2:
        return "No risk"
    elif 0 < tmin <= 2:
        return "Light frost"
    elif -2 < tmin <= 0:
        return "Moderate frost"
    else:
        return "Severe frost"

def simple_yield_model(features: dict, crop: str) -> float:
    base_yields = {
        "Irrigated corn": 12.0,
        "Irrigated sorghum": 8.0,
        "Irrigated soybean": 4.0,
        "Winter wheat": 3.5,
        "Alfalfa": 10.0,
        "Other": 5.0,
    }
    base = base_yields.get(crop, 5.0)
    seasonal_rain = features.get("seasonal_rain", 0)
    avg_sm = features.get("avg_sm", 60)
    et_fraction = features.get("et_fraction", 1.0)
    rain_effect = 0.0005 * (seasonal_rain - 100)
    sm_effect = 0.03 * (avg_sm - 60) / 10
    et_effect = (et_fraction - 1.0) * base
    y = base + rain_effect + sm_effect + et_effect
    return max(0.0, y)

def ml_yield_model(features: dict, crop: str):
    if joblib is None:
        return simple_yield_model(features, crop), False
    try:
        obj = joblib.load("data/yield_model.pkl")
        if isinstance(obj, dict) and "model" in obj and "encoder" in obj:
            model = obj["model"]
            enc = obj["encoder"]
            crop_arr = enc.transform([[crop]]) if hasattr(enc, "transform") else np.array([[0]])
            crop_encoded = crop_arr[0, 0] if crop_arr.ndim == 2 else crop_arr[0]
        else:
            model = obj
            crop_map = {
                "Irrigated corn": 0,
                "Irrigated sorghum": 1,
                "Irrigated soybean": 2,
                "Winter wheat": 3,
                "Alfalfa": 4,
                "Other": 5,
            }
            crop_encoded = crop_map.get(crop, 5)
        x = np.array([[
            features.get("seasonal_rain", 0),
            features.get("avg_sm", 60),
            features.get("et_fraction", 1.0),
            crop_encoded,
        ]])
        y = float(model.predict(x)[0])
        return max(0.0, y), True
    except Exception:
        return simple_yield_model(features, crop), False

def compute_irrigation_alerts(climate_df, sm_df, et_df):
    common_index = climate_df.index.intersection(sm_df.index).intersection(et_df.index)
    if len(common_index) < 10:
        return {"summary": "Insufficient data for composite alert."}
    c = climate_df.loc[common_index]
    s = sm_df.loc[common_index]
    e = et_df.loc[common_index]
    last_30 = common_index[-30:] if len(common_index) >= 30 else common_index
    rain_30 = c["prcp"].loc[last_30].sum()
    et_30 = e["et_mm"].loc[last_30].sum()
    et_deficit_30 = et_30 - rain_30
    et_fraction_30 = rain_30 / (et_30 + 1e-6)
    sm_latest = float(s["sm_pct_FC"].iloc[-1])
    sm_cat = classify_soil_moisture(sm_latest)
    if et_deficit_30 > 100 and sm_latest < 50:
        level = "High"
    elif et_deficit_30 > 50 and sm_latest < 70:
        level = "Moderate"
    else:
        level = "Low"
    summary = (
        f"Irrigation stress level: **{level}**. "
        f"30-day ET deficit: {et_deficit_30:.0f} mm (ET: {et_30:.0f}, P: {rain_30:.0f}). "
        f"Soil moisture status: **{sm_cat}** ({sm_latest:.0f}% of FC)."
    )
    return {
        "level": level,
        "et_deficit_30": et_deficit_30,
        "et_fraction_30": et_fraction_30,
        "sm_latest": sm_latest,
        "sm_cat": sm_cat,
        "summary": summary,
    }

def compute_gdd(climate_df, base_temp=BASE_TEMP_GDD):
    tmean = (climate_df["tmax"] + climate_df["tmin"]) / 2.0
    gdd_daily = (tmean - base_temp).clip(lower=0)
    gdd_cum = gdd_daily.cumsum()
    return gdd_daily, gdd_cum

def compute_heat_and_freeze_stats(climate_df):
    heat_days_32 = (climate_df["tmax"] >= 32).sum()
    heat_days_35 = (climate_df["tmax"] >= 35).sum()
    freeze_days_0 = (climate_df["tmin"] <= 0).sum()
    return heat_days_32, heat_days_35, freeze_days_0

@st.cache_data(show_spinner=True)
def build_county_summary(season_start, season_end):
    rows = []
    for cname, coords in KANSAS_COUNTIES.items():
        lat = coords["lat"]
        lon = coords["lon"]
        clim = get_historical_climate_ks(lat, lon, season_start, season_end)
        sm = get_soil_moisture_ks(lat, lon, season_start, season_end)
        et = get_et_ks(lat, lon, season_start, season_end)
        common_idx = clim.index.intersection(sm.index).intersection(et.index)
        if len(common_idx) < 10:
            continue
        clim = clim.loc[common_idx]
        sm = sm.loc[common_idx]
        spi_30 = compute_spi_simple(clim["prcp"], scale_days=30)
        latest_spi = float(spi_30.iloc[-1])
        latest_sm = float(sm["sm_pct_FC"].iloc[-1])
        rows.append({
            "county": cname,
            "lat": lat,
            "lon": lon,
            "SPI_30d": latest_spi,
            "SPI_class": classify_spi(latest_spi),
            "SM_pct_FC": latest_sm,
            "SM_class": classify_soil_moisture(latest_sm),
        })
    return pd.DataFrame(rows) if rows else pd.DataFrame()

def build_ks_map(selected_lat, selected_lon, selected_county=None):
    county_rows = []
    for name, coords in KANSAS_COUNTIES.items():
        county_rows.append({
            "county": name,
            "lat": coords["lat"],
            "lon": coords["lon"],
            "selected": int(name == selected_county),
        })
    df_counties = pd.DataFrame(county_rows)
    df_point = pd.DataFrame([{"lat": selected_lat, "lon": selected_lon}])
    county_layer = pdk.Layer(
        "ScatterplotLayer",
        data=df_counties,
        get_position="[lon, lat]",
        get_radius=2500,  # smaller county dots
        get_fill_color="[selected * 220, 140, 180]",
        pickable=True,
    )
    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=df_point,
        get_position="[lon, lat]",
        get_radius=6000,
        get_fill_color="[20, 120, 200]",
    )
    view_state = pdk.ViewState(
        latitude=38.5,
        longitude=-98.0,
        zoom=6,
        pitch=0,
    )
    deck = pdk.Deck(
        map_style="light",
        initial_view_state=view_state,
        layers=[county_layer, point_layer],
        tooltip={"text": "{county}"},
    )
    return deck

def build_county_summary_map(df_summary):
    if df_summary.empty:
        return None
    def color_spi(spi):
        if spi <= -1.5:
            return [200, 50, 50]
        elif spi <= -0.5:
            return [230, 120, 80]
        elif spi <= 0.5:
            return [200, 200, 200]
        elif spi <= 1.5:
            return [100, 150, 220]
        else:
            return [50, 80, 200]
    df = df_summary.copy()
    df["color"] = df["SPI_30d"].apply(color_spi)
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position="[lon, lat]",
        get_radius=8000,  # reduced size for county dots in overview map
        get_fill_color="color",
        pickable=True,
    )
    view_state = pdk.ViewState(
        latitude=38.5,
        longitude=-98.0,
        zoom=6,
        pitch=0,
    )
    deck = pdk.Deck(
        map_style="light",
        initial_view_state=view_state,
        layers=[layer],
        tooltip={"text": "{county} | SPI-30d: {SPI_30d} | SM %FC: {SM_pct_FC}"},
    )
    return deck

st.title("Kansas Drought & Frost Early Warning and Yield Forecasting Dashboard")
st.write(
    "Integrated indicators for **drought, soil moisture, frost risk, irrigation stress, "
    "GDD & heat stress, and yield forecasting** across Kansas."
)

st.sidebar.header("1. Location & Season")
location_method = st.sidebar.radio(
    "Location input method",
    ["Select by county", "Manual lat/lon"],
)

if location_method == "Select by county":
    county = st.sidebar.selectbox("County", sorted(KANSAS_COUNTIES.keys()))
    lat = KANSAS_COUNTIES[county]["lat"]
    lon = KANSAS_COUNTIES[county]["lon"]
else:
    county = None
    lat = st.sidebar.number_input("Latitude", value=39.0, format="%.4f")
    lon = st.sidebar.number_input("Longitude", value=-98.0, format="%.4f")

this_year = date.today().year
season_start = st.sidebar.date_input(
    "Season start date",
    value=date(this_year, 3, 1),
)
season_end = st.sidebar.date_input(
    "Season end date",
    value=date.today(),
)

st.sidebar.header("2. Crop & Management")
crop = st.sidebar.selectbox(
    "Crop (for advisory & yield context)",
    ["Irrigated corn", "Irrigated sorghum", "Irrigated soybean", "Winter wheat", "Alfalfa", "Other"],
)

irrigation_fraction_input = st.sidebar.slider(
    "Approximate % of ET met by irrigation (manager estimate)",
    min_value=50,
    max_value=120,
    value=90,
    step=5,
)
user_et_fraction = irrigation_fraction_input / 100.0

base_temp_ui = st.sidebar.slider(
    "Base temperature for GDD (°C)",
    min_value=0.0,
    max_value=15.0,
    value=BASE_TEMP_GDD,
    step=0.5,
)

st.sidebar.info(
    "The dashboard first uses **online data** (ERA5/ERA5-Land via Open-Meteo, "
    "OpenET-like ET). If that fails, it uses local **preprocessed fallback** data "
    "where available."
)

st.subheader("Location overview")
map_col, info_col = st.columns([2, 1])

with map_col:
    st.pydeck_chart(build_ks_map(lat, lon, county))

soil_par = get_soil_from_ssurgo_like(lat, lon)

with info_col:
    st.markdown(
        f"""
        **Selected location**
        - County: `{county if county else "manual"}`
        - Latitude: `{lat:.4f}`
        - Longitude: `{lon:.4f}`
        - Season: `{season_start}` to `{season_end}`
        - Crop: **{crop}**
        
        **Soil (SSURGO-like)**
        - Texture: `{soil_par['texture']}`
        - FC: `{soil_par['FC']:.2f}` (vol/vol)
        - PWP: `{soil_par['PWP']:.2f}` (vol/vol)
        - Root depth: `{soil_par['root_depth_mm']:.0f}` mm
        """
    )

tab_drought, tab_frost, tab_yield, tab_gdd, tab_counties = st.tabs(
    [
        "🌧️ Drought & Soil Moisture",
        "❄️ Frost & Cold Events",
        "🌾 Yield & Irrigation",
        "♨️ GDD & Heat/Freeze",
        "🗺️ County Overview",
    ]
)

climate_df = get_historical_climate_ks(lat, lon, season_start, season_end)
sm_df = get_soil_moisture_ks(lat, lon, season_start, season_end, FC=soil_par["FC"], PWP=soil_par["PWP"])
et_df = get_et_ks(lat, lon, season_start, season_end)

common_index = climate_df.index.intersection(sm_df.index).intersection(et_df.index)
climate_df = climate_df.loc[common_index]
sm_df = sm_df.loc[common_index]
et_df = et_df.loc[common_index]

if len(common_index) > 0:
    gdd_daily, gdd_cum = compute_gdd(climate_df, base_temp=base_temp_ui)
    heat32, heat35, freeze0 = compute_heat_and_freeze_stats(climate_df)
else:
    gdd_daily = pd.Series(dtype=float)
    gdd_cum = pd.Series(dtype=float)
    heat32 = heat35 = freeze0 = 0

with tab_drought:
    st.subheader("Meteorological Drought & Root-zone Soil Moisture")
    if len(common_index) == 0:
        st.error("No overlapping climate/soil/ET data – cannot compute drought indicators.")
    else:
        spi_30 = compute_spi_simple(climate_df["prcp"], scale_days=30)
        spi_90 = compute_spi_simple(climate_df["prcp"], scale_days=90)
        drought_df = pd.DataFrame({
            "prcp": climate_df["prcp"],
            "SPI_30d": spi_30,
            "SPI_90d": spi_90,
            "sm_pct_FC": sm_df["sm_pct_FC"],
            "sm_rootzone": sm_df["sm_rootzone"],
            "et_mm": et_df["et_mm"],
        })
        latest = drought_df.iloc[-1]
        spi_cat = classify_spi(latest["SPI_30d"])
        sm_cat = classify_soil_moisture(float(latest["sm_pct_FC"]))
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("SPI-30d (current)", f"{latest['SPI_30d']:.2f}", help=spi_cat)
        c2.metric("SPI-90d (current)", f"{latest['SPI_90d']:.2f}")
        c3.metric("Soil moisture (% FC)", f"{latest['sm_pct_FC']:.0f}%", help=sm_cat)
        c4.metric("Last-day ET (mm)", f"{latest['et_mm']:.1f}")
        st.write("### SPI time series")
        st.line_chart(drought_df[["SPI_30d", "SPI_90d"]])
        st.write("### Root-zone soil moisture (% of field capacity)")
        st.line_chart(drought_df[["sm_pct_FC"]])
        st.write("### Daily ET and rainfall")
        st.area_chart(drought_df[["et_mm", "prcp"]])
        with st.expander("Extension interpretation (Kansas context)"):
            st.markdown(
                f"- **SPI (30-day)** category: **{spi_cat}**  "
                f"\n- **Soil moisture**: **{sm_cat}** – latest value ~{latest['sm_pct_FC']:.0f}% of FC.  "
                f"\n- For irrigated **{crop}**, SPI < -1 and SM < 50% FC → higher drought stress and irrigation demand."
            )

with tab_frost:
    st.subheader("Frost Risk (Next 10 Days)")
    forecast_df = get_forecast_ks(lat, lon, days_ahead=10)
    forecast_df["risk"] = forecast_df["tmin_fc"].apply(classify_frost_risk)
    st.write("### Frost risk summary (next 10 days)")
    risk_counts = forecast_df["risk"].value_counts()
    st.bar_chart(risk_counts)
    st.write("### Minimum temperature forecast (°C)")
    st.line_chart(forecast_df[["tmin_fc"]])
    st.write("### Forecast table")
    st.dataframe(
        forecast_df.reset_index().rename(columns={"date": "Date", "tmin_fc": "Tmin (°C)"})
    )
    if (forecast_df["tmin_fc"] <= 0).any():
        st.warning(
            f"For **{crop}**, at least one day with Tmin ≤ 0°C is forecast. "
            "Sensitive stages (emergence, heading, flowering, tender vegetables) may be at risk."
        )
    else:
        st.success(
            f"For **{crop}**, no days with Tmin ≤ 0°C are forecast in the next 10 days "
            "(based on available data)."
        )

with tab_yield:
    st.subheader("In-Season Yield & Irrigation Status (Prototype + ML Hook)")
    if len(common_index) == 0:
        st.error("No overlapping climate/soil/ET data – cannot compute indicators.")
    else:
        total_rain = climate_df["prcp"].sum()
        avg_sm = sm_df["sm_pct_FC"].mean()
        total_et = et_df["et_mm"].sum()
        met_et = total_rain + (user_et_fraction - 1.0) * total_et
        et_fraction = met_et / (total_et + 1e-6)
        c1, c2, c3 = st.columns(3)
        c1.metric("Seasonal rainfall (mm)", f"{total_rain:.0f}")
        c2.metric("Seasonal ET (mm)", f"{total_et:.0f}")
        c3.metric("Avg soil moisture (% FC)", f"{avg_sm:.0f}%")
        alerts = compute_irrigation_alerts(climate_df, sm_df, et_df)
        st.write("### Irrigation & drought alert")
        st.markdown(alerts["summary"])
        if alerts["level"] == "High":
            st.error("High irrigation stress – consider increasing irrigation frequency/amount.")
        elif alerts["level"] == "Moderate":
            st.warning("Moderate irrigation stress – monitor crops closely, stress may emerge on lighter soils.")
        else:
            st.success("Low irrigation stress based on ET deficit and soil moisture indicators.")
        st.write("### Yield forecast (rule-based vs ML, if available)")
        features = {
            "seasonal_rain": float(total_rain),
            "avg_sm": float(avg_sm),
            "et_fraction": float(et_fraction),
        }
        y_rule = simple_yield_model(features, crop)
        y_ml, used_ml = ml_yield_model(features, crop)
        base_defaults = {
            "Irrigated corn": 12.0,
            "Irrigated sorghum": 8.0,
            "Irrigated soybean": 4.0,
            "Winter wheat": 3.5,
            "Alfalfa": 10.0,
            "Other": 5.0,
        }
        ref_default = float(base_defaults.get(crop, 5.0))
        col1, col2, col3 = st.columns(3)
        col1.metric(f"Rule-based yield for {crop} (t/ha)", f"{y_rule:.2f}")
        col2.metric(
            f"{'ML yield' if used_ml else 'ML yield (fallback to rule-based)'} (t/ha)",
            f"{y_ml:.2f}",
        )
        ref_yield = col3.number_input(
            f"Long-term average yield for this {crop} field (t/ha)",
            value=ref_default,
            min_value=0.0,
        )
        diff_pct = (y_ml - ref_yield) / (ref_yield + 1e-6) * 100
        col3.metric("vs. long-term average (ML or fallback)", f"{diff_pct:+.1f}%")
        st.caption(
            "To use a calibrated Kansas ML model, train on field or district yield data "
            "and save to data/yield_model.pkl (see train_yield_model.py)."
        )

with tab_gdd:
    st.subheader("Growing Degree Days, Heat Stress & Freeze Events")
    if len(common_index) == 0:
        st.error("No climate data available for GDD and heat/freezes.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Season total GDD", f"{gdd_cum.iloc[-1]:.0f}")
        c2.metric("Heat stress days (Tmax ≥ 32°C)", f"{heat32}")
        c3.metric("Severe heat days (Tmax ≥ 35°C)", f"{heat35}")
        st.write("### Cumulative GDD")
        gdd_df = pd.DataFrame({"GDD_cum": gdd_cum})
        st.line_chart(gdd_df)
        st.write("### Daily mean temperature vs base")
        tmean = (climate_df["tmax"] + climate_df["tmin"]) / 2.0
        temp_df = pd.DataFrame({
            "Tmean": tmean,
            f"GDD_base_{base_temp_ui}": gdd_daily,
        })
        st.line_chart(temp_df)
        st.write("### Freeze days in this season (Tmin ≤ 0°C)")
        st.metric("Number of freeze days", f"{freeze0}")

with tab_counties:
    st.subheader("Kansas County-level Drought & Soil Moisture Overview")
    st.caption(
        "Summarizes current SPI-30 and soil moisture at county centroids. "
        "Useful for Extension bulletins and statewide coordination."
    )
    if season_start >= season_end:
        st.error("Season start must be before season end to build county summary.")
    else:
        summary_df = build_county_summary(season_start, season_end)
        if summary_df.empty:
            st.warning("Could not build county summary (insufficient data).")
        else:
            map_obj = build_county_summary_map(summary_df)
            if map_obj is not None:
                st.pydeck_chart(map_obj)
            st.write("### County summary table")
            st.dataframe(
                summary_df[["county", "SPI_30d", "SPI_class", "SM_pct_FC", "SM_class"]]
                .sort_values("county")
                .reset_index(drop=True)
            )
