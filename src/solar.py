import numpy as np

from climate import DAYS_PER_YEAR, extraRad, sunsetHourAngle
from params import GROUND_ALBEDO

NORTH_AZ = 0

def faceNormal(az_deg, alt_deg):
    az, alt = np.radians(az_deg - NORTH_AZ), np.radians(alt_deg)
    return np.array([np.cos(alt)*np.sin(az), np.cos(alt)*np.cos(az), np.sin(alt)])

def beamRatio(normal, lat, steps=96): # Rb for each day of the year
    days = np.arange(DAYS_PER_YEAR)
    phi = np.radians(lat)
    delta = (0.409*np.sin(2*np.pi*(days+1)/DAYS_PER_YEAR - 1.39))[:, None]
    ws = sunsetHourAngle(days, lat)[:, None]
    w = ws * ((np.arange(steps) + 0.5)/steps*2 - 1)   # hour angle, sunrise -> sunset
    east = -np.cos(delta)*np.sin(w)
    north = np.cos(phi)*np.sin(delta) - np.sin(phi)*np.cos(delta)*np.cos(w)
    up = np.sin(phi)*np.sin(delta) + np.cos(phi)*np.cos(delta)*np.cos(w)
    cos_inc = normal[0]*east + normal[1]*north + normal[2]*up
    return np.maximum(cos_inc, 0).sum(axis=1) / up.sum(axis=1)

def diffuseFraction(kt, ws): # Erbs et al. (1982), daily
    winter = ws <= np.radians(81.4)
    low = np.where(winter,
                   1 - 0.2727*kt + 2.4495*kt**2 - 11.9514*kt**3 + 9.3879*kt**4,
                   1 + 0.2832*kt - 2.5557*kt**2 + 0.8448*kt**3)
    return np.where(kt < np.where(winter, 0.715, 0.722), low, np.where(winter, 0.143, 0.175))

def faceIrradiance(ghi, az_deg, alt_deg, lat): # MJ/m2/day on the face
    days = np.arange(len(ghi))
    normal = faceNormal(az_deg, alt_deg)
    diffuse = ghi * diffuseFraction(ghi / extraRad(days, lat), sunsetHourAngle(days, lat))
    beam = ghi - diffuse
    rb = beamRatio(normal, lat)[days % DAYS_PER_YEAR]
    sky = (1 + normal[2]) / 2                          # 1 = roof, 0.5 = wall, 0 = underside
    return beam*rb + diffuse*sky + ghi * GROUND_ALBEDO * (1 - sky)
