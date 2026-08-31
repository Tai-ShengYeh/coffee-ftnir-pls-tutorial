clc;close;clear all
filename='Mid_InfraredSpectraCoffee.xlsx';
data=readtable(filename, 'Sheet',3);
X=table2array(data(2:end,2:end));
%Colors predefined
n1=[126 24 145]/256;
n2=[231 36 121]/256;
n3=[252 199 55]/256;
n4=[54 194 206]/256;
[numSpectra, Wavenumber]=size(X);
NLVsMax=min([numSpectra, Wavenumber])-1;
fprintf('Spectral dataset loaded: %d spectrum × %d Wavenumber.\n',numSpectra, Wavenumber);
fprintf('Maximum number of principal components to extract from spectral dataset: %d\n', NLVsMax);
NLVs=input('Define the number of principal components to analyze the spectral data: ');
[loading,score,latent,tsquared,explained,mu]=pca(X,"Algorithm","svd","Centered",true,"NumComponents",NLVs);
sd=std((X),0,2);
RSS=sum(((X)-score*loading').^2,2);
subplot(3,2,1)
bar(explained,'FaceColor', n1);xlabel('Principal components');ylabel('Explained variance (%)');
subplot(3,2,2)
plot(cumsum(explained), '-s', 'LineWidth',1,"Color",n4,"MarkerFaceColor",n4);ylim([min(cumsum(explained))-0.2 100.1])
xlabel('Number of principal components');ylabel('Cumulative explained variance (%)');
subplot(3,2,3)
plot(1:length(RSS),RSS,'o',"Color",n2,"MarkerFaceColor",n2);xlabel('Number of observations');ylabel('Residual Sum Squares (RSS)');ylim([min(RSS)-0.05 max(RSS)+0.05]);yline(prctile(RSS,95),'--','95% Threshold');hold on;yline(prctile(RSS,97.2),'b--','97.5% Threshold');hold on;yline(prctile(RSS,99),'r--','99% Threshold')
subplot(3,2,4)
plot(1:length(tsquared),tsquared,'o',"Color",n3,"MarkerFaceColor",n3);xlabel('Number of observations');ylabel('Hotelling T-Squared (T^2)');yline(prctile(tsquared,95),'--','95% Threshold');hold on;yline(prctile(tsquared,97.2),'b--','97.5% Threshold');hold on;yline(prctile(tsquared,99),'r--','99% Threshold')
subplot(3,2,5)
plot(score(1:27,1),score(1:27,2),'s',"Color",n1,"MarkerFaceColor",n1);hold on;plot(score(28:54,1),score(28:54,2),'s',"Color",n2,"MarkerFaceColor",n2);
xlabel(['PC1 (' num2str(explained(1,:), '%.2f') '%)']);ylabel(['PC2 (' num2str(explained(2,:), '%.2f') '%)']);xlim([min(score(:,1))-0.05 max(score(:,1))+0.05]);ylim([min(score(:,2))-0.05 max(score(:,2))+0.05]);xline(0,'--');yline(0,'--');TI=legend('Parchment','Green coffee','Location', 'northwest');
subplot(3,2,6)
W=table2array(data(1,2:end));
plot(W',loading(:,1),'-',"Color",n1);hold on;plot(W',loading(:,2),'-',"Color",n2);
xlabel('Wavenumber (cm^-^1)');ylabel('Loadings');ylim([min(min([loading(:,1) loading(:,2)])) max(max([loading(:,1) loading(:,2)]))]);hold on;yline([-0.04 0.04],'--');TI=legend(['PC1 (' num2str(explained(1,:), '%.2f') '%)'],['PC2 (' num2str(explained(2,:), '%.2f') '%)'],'Location', 'northwest');title(TI, 'PC (Explained variance %)')
set(gca, 'XDir', 'reverse')