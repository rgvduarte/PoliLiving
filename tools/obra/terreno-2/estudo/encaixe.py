import cv2, numpy as np, json
m=cv2.imread('/root/.claude/uploads/90e1112f-bea7-59a2-8efb-6196b16a412e/9a549e1a-image.jpg'); 
o=cv2.imread('orto-longe.jpg'); print(m.shape,o.shape)   # o: 800x600 m em 1600x1200, 0,5 m por ponto
s=cv2.SIFT_create(12000,contrastThreshold=0.01); g=lambda i: cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY))
mk=np.full(m.shape[:2],255,np.uint8); mk[700:,1055:]=0; mk[:16]=0
k1,d1=s.detectAndCompute(g(m),mk); k2,d2=s.detectAndCompute(g(o),None)
mt=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.82*b.distance]
p=np.float32([k1[a.queryIdx].pt for a in mt]); q=np.float32([k2[a.trainIdx].pt for a in mt])
A,i=cv2.estimateAffine2D(p,q,ransacReprojThreshold=4,maxIters=200000,confidence=.9999); S,j=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=4,maxIters=200000,confidence=.9999)
print(len(mt),i.sum(),j.sum()); print(A,'\n',S); r=np.linalg.norm((p[i[:,0]>0]@A[:,:2].T+A[:,2])-q[i[:,0]>0],axis=1); print('erro m',(r.mean()*.5).round(2),(r.max()*.5).round(2))
np.save('A.npy',A)
