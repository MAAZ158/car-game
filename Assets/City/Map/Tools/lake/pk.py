import pickle,math,numpy as np,sys
sys.path.insert(0,'/home/claude/kita')
from kbase import *
F=pickle.load(open('lake.pkl','rb'));TR=pickle.load(open('terrain.pkl','rb'));H=TR['H'];WL=TR['WL']
def h(x,z):
    a,b=(x-TR['X0'])/4-.5,(z-TR['Z0'])/4-.5;i,j=int(a),int(b);i=max(0,min(H.shape[1]-2,i));j=max(0,min(H.shape[0]-2,j));u,v=a-i,b-j
    return float(H[j,i]*(1-u)*(1-v)+H[j,i+1]*u*(1-v)+H[j+1,i]*(1-u)*v+H[j+1,i+1]*u*v)
def sd(x,z):
    i,j=int((x-TR['X0'])/4),int((z-TR['Z0'])/4);S=TR['s'];return float(S[j,i]) if 0<=i<S.shape[1] and 0<=j<S.shape[0] else 999
