#importing required libraries

from flask import Flask, request, render_template

import requests
import hashlib

import numpy as np
import pandas as pd
#from sklearn import metrics
import warnings
import pickle
from convert import convertion
warnings.filterwarnings('ignore')
from feature import FeatureExtraction

file = open("newmodel.pkl","rb")
gbc = pickle.load(file)
file.close()

#NORMALIZE URL BEFORE CHECKING FEEDS
from urllib.parse import urlparse

def normalize_url(url):
    parsed = urlparse(url)
    return parsed.netloc + parsed.path




#I added this line for Whether fake/safe url really exists or not
import socket

def website_exists(url):
    try:
        parsed = urlparse(url)
        domain = parsed.netloc

        # 1️⃣ DNS check (MOST IMPORTANT)
        socket.gethostbyname(domain)

        # 2️⃣ HTTP check (soft)
        headers = {
            "User-Agent": "Mozilla/5.0"
        }
        r = requests.head(
            url,
            headers=headers,
            timeout=5,
            allow_redirects=True
        )

        return r.status_code < 500
    except:
        return False








app = Flask(__name__)
#from flask import Flask, render_template, request
@app.route("/")
def home():
    return render_template("index.html")
"""@app.route('/result',methods=['POST','GET'])
def predict():
    if request.method == "POST":
        url = request.form["name"]
        obj = FeatureExtraction(url)
        x = np.array(obj.getFeaturesList()).reshape(1,30)
    
        y_pred =gbc.predict(x)[0]"""
#prediction function
@app.route('/result', methods=['POST','GET'])
def predict():
    if request.method == "POST":
        url = request.form["name"]

        # 1️⃣ Domain must exist
        if not website_exists(url):
            return render_template(
                "index.html",
                name=[url, "Not Safe", "Domain does not exist"]
            )

        # 2️⃣ OpenPhish (confirmed phishing domains)
        if not openphish_check(url):
            return render_template(
                "index.html",
                name=[url, "Not Safe", "Listed in OpenPhish"]
            )

        # 3️⃣ PhishTank (confirmed phishing)
        if not phishtank_check(url):
            return render_template(
                "index.html",
                name=[url, "Not Safe", "Confirmed phishing (PhishTank)"]
            )

        # 4️⃣ ML model (heuristics)
        obj = FeatureExtraction(url)
        x = np.array(obj.getFeaturesList()).reshape(1, 30)
        y_pred = gbc.predict(x)[0]

        name = convertion(url, int(y_pred))
        return render_template("index.html", name=name)





#phish tank api check layer
def phishtank_check(url):
    try:
        api_url = "https://checkurl.phishtank.com/checkurl/"
        data = {
            "url": url,
            "format": "json"
        }
        headers = {
            "User-Agent": "phishtank-client"
        }

        r = requests.post(api_url, data=data, headers=headers, timeout=5)
        result = r.json()

        results = result.get("results", {})

        # Only flag if CONFIRMED phishing
        if results.get("valid") is True and results.get("in_database") is True:
            return False

        return True
    except:
        return True



#openphis api check layer
def openphish_check(url):
    try:
        feed_url = "https://openphish.com/feed.txt"
        r = requests.get(feed_url, timeout=5)

        input_domain = urlparse(url).netloc.lower()

        phishing_domains = set(
            urlparse(line).netloc.lower()
            for line in r.text.splitlines()
        )

        return input_domain not in phishing_domains
    except:
        return True




            #1 is safe
            #-1 is unsafe
        #y_pro_phishing = gbc.predict_proba(x)[0,0]
        #y_pro_non_phishing = gbc.predict_proba(x)[0,1]
            # if(y_pred ==1 ):
        #3pred = "It is {0:.2f} % safe to go ".format(y_pro_phishing*100)
        #xx =y_pred
        name=convertion(url,int(y_pred))
        return render_template("index.html", name=name)
@app.route('/usecases', methods=['GET', 'POST'])
def usecases():
    return render_template('usecases.html')
if __name__ == "__main__":
    app.run(debug=True)
