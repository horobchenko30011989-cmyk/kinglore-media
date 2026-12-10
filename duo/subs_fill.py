#!/usr/bin/env python3
"""Подставляет в реплику живое число подписчиков Instagram.
{N} {SUBS} {N_CAP} {NEXT} {NEXT_CAP} -> словами, с правильным падежом.
usage: python3 subs_fill.py  (печатает текущие значения)"""
import json,urllib.request
U=["","один","два","три","четыре","пять","шесть","семь","восемь","девять","десять","одиннадцать","двенадцать","тринадцать","четырнадцать","пятнадцать","шестнадцать","семнадцать","восемнадцать","девятнадцать"]
T=["","","двадцать","тридцать","сорок","пятьдесят","шестьдесят","семьдесят","восемьдесят","девяносто"]
HU=["","сто","двести","триста","четыреста","пятьсот","шестьсот","семьсот","восемьсот","девятьсот"]
def _h(n,fem=False):
    r=[HU[n//100]]; n%=100
    if n<20: w=U[n]
    else: w=(T[n//10]+" "+U[n%10]).strip()
    if fem: w=w.replace("один","одна").replace("два","две") if w.split()[-1:] in (["один"],["два"]) else w
    r.append(w); return " ".join(x for x in r if x)
def ru(n):
    if n==0: return "ноль"
    th,r=divmod(n,1000); out=[]
    if th:
        k=th%100
        f="тысяч" if 11<=k<=14 else {1:"тысяча",2:"тысячи",3:"тысячи",4:"тысячи"}.get(k%10,"тысяч")
        out.append(f if th==1 else _h(th,True)+" "+f)
    if r: out.append(_h(r))
    return " ".join(out)
def count():
    u="https://graph.facebook.com/v21.0/17841438075419885?fields=followers_count"
    return json.load(urllib.request.urlopen(u))["followers_count"]
def subs(n):
    n%=100
    if 11<=n<=14: return "подписчиков"
    return {1:"подписчик",2:"подписчика",3:"подписчика",4:"подписчика"}.get(n%10,"подписчиков")
def nxt(n):
    step=5 if n<100 else 50 if n<1000 else 500
    return (n//step+1)*step
def fill(text,n=None):
    n=count() if n is None else n
    w=ru
    v={"N":w(n),"N_CAP":w(n).capitalize(),"SUBS":subs(n),"NEXT":w(nxt(n)),"NEXT_CAP":w(nxt(n)).capitalize()}
    return text.format(**v)
if __name__=="__main__":
    n=count(); print(n, fill("Нас уже {N} {SUBS}! Скоро будет {NEXT}.",n))
    for t in (21,23,26,112,1003): print(t, fill("{N_CAP} {SUBS} — дальше {NEXT}",t))
