# -*- coding: utf-8 -*-
"""
Created on Thu Jun  5 16:16:29 2025

@author: Lab
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import pandas as pd
import os
import re

def get_filenames(directory, chan, filetype = '.tif'):
    '''gets all filenames corresponding to input channel
    str, str -> 2D list of match objects'''
    
    tif_pattern = re.compile(".*" + chan + ".*" + filetype)
    tif_files = [f for f in os.listdir(directory) if re.match(tif_pattern, f)]
    return tif_files 

def ExpDis(x,m):
    return (1/m)*np.exp(-(1/m)*(x))

def linfit(x, m, b):
    return m*x + b

# -----------------------------------------------------------------------------

## Directory to Analyze
dir = r"\\10.67.15.232\lab\Morgane\MV565-566-567-568-569-570-571-572-573-574-575-576_25-11-19_MEFs WT DMSO - Puro - HRN -  CT -10HR_Hspa8 Cy3 EEF1A1 Cy5 Dcp1a Cy7_Rep3\bigFISH_In"


## initialize figure
fig = plt.figure(figsize = (14, 8))

# Pbody Channel
pbody_chan = '640S'

## Specify subdirectories to include
Conditions = [
                 'HRN_CT', 
                 'HRN_2HR',
                 'HRN_3HR',
                 'HRN_4HR',
                 'HRN_6HR',
                 'HRN_8HR',
                 'HRN_10HR',
               ]

# Control Condition
control_cond = 'HRN_CT'

#Bounds for fitting (each list needs same # elements as Conditions)
low1 = [500, 500, 300, 500, 300, 300, 500] #lower intensity bound for population 1
up1 = [800, 1000, 800, 800, 800, 1000, 1000] #upper intensity bound for population 1
low2 = [800, 1000, 800, 800, 800, 1000, 1000] #lower intensity bound for population 2
up2  = [1000, 4000, 4000, 4000, 1000, 3000, 4000] #upper intensity bound for population 2

# -----------------------------------------------------------------------------

thresholds = []
count = 1
#Loop through each condition
numel = len(Conditions)
for i in range(numel): 
    c = Conditions[i]
    seed_files = get_filenames(os.path.join(dir, c, 'SpotDetect'), pbody_chan, '.csv')
    Amps = []
    #Loop through each file to extrac0 spot intensities
    if c == control_cond:
        for f in range(len(seed_files)): #change to increase number of data
            seeds = pd.read_csv(os.path.join(dir, c, 'SpotDetect', seed_files[f]))
            V = seeds['V'].to_list()
            Amps+=V
    else:
        for f in range(len(seed_files)): #change to increase number of data
            seeds = pd.read_csv(os.path.join(dir, c, 'SpotDetect', seed_files[f]))
            V = seeds['V'].to_list()
            Amps+=V
    
    #print(len(Amps))
    #Compute CCDF of Amps distribution
    x = np.sort(Amps)
    y = 1.0 - np.arange(1, len(x)+1) / len(x)  # CCDF (Complementary CDF)
    #print(y)
    ylog = np.log(np.maximum(y, 1e-10))  # avoid log(0)
    #xlog = np.log(np.maximum(y, 1e-10))  # avoid log(0)

    #Compute linear fit of semi-log CCDF for lower intensities
    inds = np.where((x>low1[count-1]) & (x<up1[count-1]))
    popt1, pcov1 = curve_fit(linfit, x[inds], ylog[inds], p0 = [-100, 10])
    x1 = np.arange(200,up1[count-1]+500,10)
    fit1 = linfit(x1, *popt1)
    fit1 = np.exp(fit1)

    #Compute linear fit of semi-log CCDF for higher intensities
    inds2 = np.where((x>low2[count-1]) & (x<up2[count-1]))
    
    if len(x[inds2]) == 0:
        print(c, "0 P-Body Skipped")
        continue
    elif len(x[inds2]) == 1:
        print(c, "1 P-Body Skipped")
        continue
    
    popt2, pcov2 = [0, 0], [0,0]
    popt2, pcov2 = curve_fit(linfit, x[inds2], ylog[inds2], p0 = [-50, 0.5])
    x2 = np.arange(500, 8000,10)
    fit2 = linfit(x2, *popt2)
    fit2 = np.exp(fit2)
    
    #Set threshold to point of intersection intensity (two-fit)
    thresh = (popt2[1] - popt1[1])/(popt1[0]-popt2[0])
    thresholds.append(thresh)
    #Plot CCDF for and fits
    ax = plt.subplot(3, 3, count)
    ax.errorbar(x, y, fmt = 'k.', ms = 3.0)
    
    #ax.set_xscale('log') 

    ax.plot(x1, fit1)
    ax.plot(x2, fit2)
    ax.scatter(thresh, np.exp(linfit(thresh, *popt2)), color = 'r',  label = 'Threshold = ' + str(round(thresh, 0)))
    ax.set_title(c, fontsize = 16)
    ax.set_xlim([50,6000]) #adjust x bounds if needed
    ax.set_ylim([10**(-6), 10]) #adjust y bounds if needed
    ax.set_yscale('log')
    ax.legend(fontsize = 8)
    ax.set_xlabel(r'Seed Intensity (a.u.)', fontsize = 12)
    ax.set_ylabel('CCDF', fontsize = 12)

    count += 1

fig.supxlabel(r'Seed Intensity (a.u.)', fontsize = 16)
fig.supylabel('CCDF', fontsize = 16)
plt.tight_layout()
plt.show()





