clc; clear; close; warning('off','all');
filename = 'WorkingSorptionIsotherms.xlsx';
data = readtable(filename);
rng(1234)
ModelingProcedure = input(['Please choose one of the following options:\n' ...
    '1. Fit the sorption isotherms independently for each coffee type\n' ...
    '2. Model the sorption isotherms simultaneously, incorporating the coffee type as a variable\n']);

numTreesList = [1, 50, 100, 500, 1000, 5000, 10000];
bestRMSE = inf;
bestModel = [];
if ModelingProcedure == 1
    coffeetype = input('Select coffee type to model: \n1. Parchment\n2. Parchment Coffee\n3. Green Coffee\n');
    X = table2array(data(data.Samples == coffeetype, 4:6));
    [rows, cols] = size(X);
    fprintf('The dataset comprises a matrix of %d rows and %d columns.\n', rows, cols);
    % Split
    cv = cvpartition(size(X,1), 'HoldOut', 0.25);
    Xtrain = X(training(cv),1:2);
    Ytrain = X(training(cv),3);
    Xtest = X(test(cv),1:2);
    Ytest = X(test(cv),3);
elseif ModelingProcedure == 2
    disp('The dataset on working sorption isotherms has been successfully loaded and prepared for analysis');
    X = table2array(data(:, [1,4,5,6]));
    [rows, cols] = size(X);
    cv = cvpartition(size(X,1), 'HoldOut', 0.25);
    Xtrain = X(training(cv), 1:3);
    Ytrain = X(training(cv), 4);
    Xtest = X(test(cv), 1:3);
    Ytest = X(test(cv), 4);
else
    error('Invalid option selected.');
end
% Store results for each number of trees
results = cell(length(numTreesList), 6);

for i = 1:length(numTreesList)
    numTrees = numTreesList(i);
    rfModel = TreeBagger(numTrees, Xtrain, Ytrain, ...
                         'Method', 'regression', 'OOBPrediction', 'off', ...
                         'MinLeafSize', 1);
    % Predictions
    Ytrainpred = predict(rfModel, Xtrain);
    Ytestpred = predict(rfModel, Xtest);
    % Metrics
    RMSEtrain = sqrt(mean((Ytrain - Ytrainpred).^2));
    RMSEtest = sqrt(mean((Ytest - Ytestpred).^2));
    MREtrain = mean(abs((Ytrain - Ytrainpred)./Ytrain)) * 100;
    MREtest = mean(abs((Ytest - Ytestpred)./Ytest)) * 100;
    R2train = (1 - sum((Ytrain - Ytrainpred).^2) / sum((Ytrain - mean(Ytrain)).^2)) * 100;
    R2test = (1 - sum((Ytest - Ytestpred).^2) / sum((Ytest - mean(Ytest)).^2)) * 100;
    
    results{i,1} = numTrees;
    results{i,2} = RMSEtrain;
    results{i,3} = RMSEtest;
    results{i,4} = MREtest;
    results{i,5} = R2test;
    results{i,6} = R2train;
    
    if RMSEtest < bestRMSE
        bestRMSE = RMSEtest;
        bestModel = rfModel;
        Ytrainpred_best = Ytrainpred;
        Ytestpred_best = Ytestpred;
        RMSEtrain_best = RMSEtrain;
        RMSEtest_best = RMSEtest;
        MREtrain_best = MREtrain;
        MREtest_best = MREtest;
        R2train_best = R2train;
        R2test_best = R2test;
        bestNumTrees = numTrees;
    end
end

% Show best model results
fprintf('Best Random Forest model uses %d trees.\n', bestNumTrees);
fprintf('Training RMSE: %.4f\n', RMSEtrain_best);
fprintf('Test RMSE: %.4f\n', RMSEtest_best);
fprintf('Training MRE: %.4f%%\n', MREtrain_best);
fprintf('Test MRE: %.4f%%\n', MREtest_best);
fprintf('Training R²: %.4f%%\n', R2train_best);
fprintf('Test R²: %.4f%%\n', R2test_best);

% Display metrics in table
f = figure;
n1=[124 68 79]/256;n2=[159 82 85]/256;n3=[225 106 84]/256;n4=[243 158 96]/256;n5=[58 57 96]/256;n8=[250 255 197]/256;

columnNames = {'NumTrees', 'RMSE Train', 'RMSE Test', 'MRE Test (%)','R² Train (%)','R² Test (%)'};
uitable('Data', results, 'ColumnName', columnNames, 'Position', [180 660 560 142],'FontSize',10);
uicontrol('Style', 'text', 'String', 'Random Forest Results for Different Tree Counts', ...
          'Position', [180, 810, 560, 20], 'FontSize', 12, 'FontWeight', 'bold', ...
          'BackgroundColor', get(f, 'Color'), 'HorizontalAlignment', 'center');

% Plots
subplot(2,2,1);
plot(Ytrain, Ytrainpred_best, 's', 'Color', n3, 'MarkerFaceColor', n3);
hold on; plot([min(Ytrain) max(Ytrain)], [min(Ytrain) max(Ytrain)], 'k--');
xlabel('Experimental'); ylabel('Predicted'); title('Training Set');

subplot(2,2,2);
plot(Ytest, Ytestpred_best, 's', 'Color', n5, 'MarkerFaceColor', n5);
hold on; plot([min(Ytest) max(Ytest)], [min(Ytest) max(Ytest)], 'k--');
xlabel('Experimental'); ylabel('Predicted'); title('Test Set');

subplot(2,2,3);
plot(Xtrain(:,end), Ytrain, 's', 'Color', n1, 'MarkerFaceColor', n1); hold on;
plot(Xtrain(:,end), Ytrainpred_best, '.', 'Color', n8, 'MarkerFaceColor', n8);
xlabel('a_w'); ylabel('X_e'); legend('Experimental','Predicted'); title('Train');

subplot(2,2,4);
plot(Xtest(:,end), Ytest, 's', 'Color', n2, 'MarkerFaceColor', n2); hold on;
plot(Xtest(:,end), Ytestpred_best, '.', 'Color', n4, 'MarkerFaceColor', n4);
xlabel('a_w'); ylabel('X_e'); legend('Experimental','Predicted'); title('Test');
