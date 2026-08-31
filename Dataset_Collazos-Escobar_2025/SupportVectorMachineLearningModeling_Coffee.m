clc;clear;close;warning('off','all')
filename='WorkingSorptionIsotherms.xlsx';
data=readtable(filename);
rng(1234)
% Prompt the user to choose between modeling by coffee type or a multivariate model
% that includes the coffee type as a feature
ModelingProcedure = input('Please choose one of the following options:\n1. Fit the sorption isotherms independently for each coffee type\n2. Model the sorption isotherms simultaneously, incorporating the coffee type as a variable within the mathematical framework\n');
if ModelingProcedure == 1
% Prompt the user to select the type of coffee to model
coffeetype=input('Select coffee type to model: \n1. Parchment\n2. Parchment Coffee\n3. Green Coffee\n');
switch coffeetype
    case 1
        disp('The dataset on parchment isotherms has been successfully loaded and prepared for analysis');
        X=table2array(data(data.Samples==coffeetype, 4:6));
        [rows, cols]=size(X);
        fprintf('The dataset comprises a matrix of %d rows and %d columns.\n', rows, cols);
    case 2
        disp('The dataset on parchment coffee isotherms has been successfully loaded and prepared for analysis');
        X=table2array(data(data.Samples==coffeetype, 4:6));
        [rows, cols]=size(X);
        fprintf('The dataset comprises a matrix of %d rows and %d columns.\n', rows, cols);
    case 3
        disp('The dataset on green coffee isotherms has been successfully loaded and prepared for analysis');
        X=table2array(data(data.Samples==coffeetype, 4:6));
        [rows, cols]=size(X);
        fprintf('The dataset comprises a matrix of %d rows and %d columns.\n', rows, cols); 
    otherwise
        error('Invalid option selected. Please choose 1, 2, or 3.');
end
% Split data into training (75%) and validation (25%)
cv=cvpartition(size(X,1),'HoldOut',0.25);
Xtrain=X(training(cv),1:2);
Ytrain=X(training(cv),3);
Xtest=X(test(cv),1:2);
Ytest=X(test(cv),3);
% Define the parameter grid for Random Search optimization
Cvalues=[0.1, 1, 10, 100]; % Regularization parameter values
kernels={'linear', 'gaussian', 'polynomial'}; % Available kernel functions
epsilonvalues=[0.01, 0.1, 0.2, 0.5]; % Epsilon values for the SVM regression model
bestRMSE=inf; % Initialize the best RMSE to infinity for comparison
bestC=0; % Initialize the best C parameter
bestepsilon=0; % Initialize the best epsilon parameter
bestkernel=''; % Initialize the best kernel function
bestmodel=[]; % Placeholder for the best fitted model
% Random Search Procedure - Randomly sample combinations of the hyperparameters
numsearches=50; % Set the number of random search iterations
% Initialize a cell array to store results
results=cell(numsearches,4);
for i=1:numsearches
    % Randomly select values from the hyperparameter grid
    C=Cvalues(randi(length(Cvalues))); % Randomly select a C value
    kernel=kernels{randi(length(kernels))}; % Randomly select a kernel function
    epsilon=epsilonvalues(randi(length(epsilonvalues))); % Randomly select an epsilon value
    % Train the SVM regression model with the randomly selected hyperparameters
    svmmodel=fitrsvm(Xtrain, Ytrain, 'KernelFunction', kernel,'BoxConstraint', C, 'Epsilon', epsilon, 'Standardize', true);
    % Make predictions using the trained model for training and testing sets
    Ytrainpred=predict(svmmodel, Xtrain);  % Predicted values for the training data
    Ytestpred=predict(svmmodel, Xtest);    % Predicted values for the test data
    % Calculate RMSE (Root Mean Squared Error) for the test data
    RMSEtest=sqrt(mean((Ytest-Ytestpred).^2));  % RMSE for the test set
    % Store the parameter combination and corresponding performance metrics in the cell array
    results{i, 1}=C;         % Store C
    results{i, 2}=epsilon;     % Store epsilon
    results{i, 3}=kernel;      % Store kernel
    results{i, 4}=RMSEtest;    % Store RMSE for test set
    % If the current model yields a better RMSE, update the best model
    if RMSEtest<bestRMSE
        bestRMSE=RMSEtest;
        bestC=C;
        bestepsilon=epsilon;
        bestkernel=kernel;
        bestmodel=svmmodel;
    end
end
% Output the best model's parameters and RMSE for the test set
fprintf('Optimal SVM model parameters:\n');
fprintf('C: %.2f, Epsilon: %.2f, Kernel: %s\n', bestC, bestepsilon, bestkernel);
fprintf('Minimum RMSE for the test set: %.4f\n', bestRMSE);
% Obtain predictions for the training and test sets using the best model
Ytrainpredbest=predict(bestmodel, Xtrain);
Ytestpredbest=predict(bestmodel, Xtest);
% Compute RMSE for the training and testing sets
RMSEtrainbest=sqrt(mean((Ytrain-Ytrainpredbest).^2)); % RMSE for the training set
RMSEtestbest=sqrt(mean((Ytest-Ytestpredbest).^2)); % RMSE for the test set
% Calculate MRE (Mean Relative Error) for the training and testing sets
MREtrainbest=mean(abs((Ytrain-Ytrainpredbest)./Ytrain))*100; % MRE for the training set
MREtestbest=mean(abs((Ytest-Ytestpredbest)./Ytest))*100;   % MRE for the test set
% Calculate R² (R-squared) for the training and testing sets
R2trainbest=(1-sum((Ytrain-Ytrainpredbest).^2)/sum((Ytrain-mean(Ytrain)).^2))*100; % R² for training
R2testbest=(1-sum((Ytest-Ytestpredbest).^2)/sum((Ytest-mean(Ytest)).^2))*100;   % R² for testing
% Output the performance metrics for the best model
fprintf('Training RMSE: %.4f\n', RMSEtrainbest);
fprintf('Test RMSE: %.4f\n', RMSEtestbest);
fprintf('Training MRE: %.4f%%\n', MREtrainbest);
fprintf('Test MRE: %.4f%%\n', MREtestbest);
fprintf('Training R²: %.4f\n', R2trainbest);
fprintf('Test R²: %.4f\n', R2testbest);

% Plot the experimental vs predicted Y values for both the training and testing sets
f=figure;
%%Set Colors
n1=[124 68 79]/256;n2=[159 82 85]/256;n3=[225 106 84]/256;n4=[243 158 96]/256;n5=[58 57 96]/256;n6=[94 104 109]/256;n7=[169 191 168]/256;n8=[250 255 197]/256;
% Adding the table of optimal model parameters and RMSE
columnNames={'Optimal hyperparameters', 'Training (75%)', 'Validation (25%)'};
rowNames={'C', 'Epsilon', 'Kernel function', 'RMSE', 'MRE (%)', 'R²(%)'};
data={bestC, [], []; 
        bestepsilon, [], []; 
        bestkernel, [], [];
        [], RMSEtrainbest, RMSEtestbest;
        [], MREtrainbest, MREtestbest;
        [], R2trainbest, R2testbest};
% Create table in the subplot
tablePosition=[180 660 480 142];
uitable('Data', data, 'ColumnName', columnNames, 'RowName', rowNames, 'Position', tablePosition,'FontSize',10);
titlePosition=[tablePosition(1), tablePosition(2) + tablePosition(4) + 10, tablePosition(3), 20]; % Ajustar la posición
uicontrol('Style', 'text', 'String', 'Optimal SVM model hyperparameters and goodness of fit', ...
          'Position', titlePosition, 'FontSize', 12, 'FontWeight', 'bold', 'BackgroundColor', get(f, 'Color'), ...
          'HorizontalAlignment', 'center');
subplot(3,2,2)
C=cell2mat(results(:,1));
Epsilon=cell2mat(results(:,2));
Kernel=results(:,3);
RMSE=cell2mat(results(:,4));
kernel_types=unique(Kernel);
colors={'r', 'b', 'g'}; 
view(3);
hold on;
for i=1:length(kernel_types)
    idx=strcmp(Kernel, kernel_types{i});
    C_kernel=C(idx);
    Epsilon_kernel=Epsilon(idx);
    RMSE_kernel=RMSE(idx);
    X=[ones(size(C_kernel)), C_kernel, Epsilon_kernel, C_kernel .* Epsilon_kernel];
    b=X\RMSE_kernel; 
    [C_grid, Epsilon_grid]=meshgrid(linspace(min(C), max(C), 30), linspace(min(Epsilon), max(Epsilon), 30));
    X_pred=[ones(numel(C_grid),1), C_grid(:), Epsilon_grid(:), (C_grid(:) .* Epsilon_grid(:))];
    RMSE_pred=X_pred * b;
    RMSE_grid=reshape(RMSE_pred, size(C_grid));
    surfc(C_grid, Epsilon_grid, RMSE_grid, 'FaceAlpha', 0.5, 'EdgeColor', 'none', 'FaceColor', colors{i}, 'DisplayName', kernel_types{i});
end
xlabel('C');
ylabel('Epsilon');
zlabel('Predicted RMSE');
title('Response Surfaces for Different Kernel Functions');
colormap jet;
colorbar;
legend(kernel_types{1},'',kernel_types{2},'',kernel_types{3},'', 'Location', 'Best');
shading interp;
hold off;
subplot(3,2,3);plot(Xtrain(:,2), Ytrain, 's', 'Color', n1, 'MarkerFaceColor', n1);hold on;
plot(Xtrain(:,2), Ytrainpredbest, '.', 'Color', n8, 'MarkerFaceColor', n8);hold off;xlabel('a_w');ylabel('X_e (%d.b.)');legend('Experimental (75%)','Predicted (75%) by SVM')
subplot(3,2,4);plot(Xtest(:,2), Ytest, 's', 'Color', n2, 'MarkerFaceColor', n2);hold on;
plot(Xtest(:,2), Ytestpredbest, '.', 'Color', n4, 'MarkerFaceColor', n4);hold off;xlabel('a_w');ylabel('X_e (%d.b.)');legend('Experimental (25%)','Predicted (25%) by SVM')
subplot(3,2,5);plot(Ytrain, Ytrainpredbest, 's', 'Color', n3, 'MarkerFaceColor', n3);hold on;
plot([min(Ytrain) max(Ytrain)],[min(Ytrainpredbest) max(Ytrainpredbest)],'k--');hold off;xlabel('Experimental X_e (%d.b.)');ylabel('Predicted X_e (%d.b.)');legend('75%')
subplot(3,2,6);plot(Ytest, Ytestpredbest, 's', 'Color', n5, 'MarkerFaceColor', n5);hold on;
plot([min(Ytest) max(Ytest)],[min(Ytestpredbest) max(Ytestpredbest)],'k--');hold off;xlabel('Experimental X_e (%d.b.)');ylabel('Predicted X_e (%d.b.)');legend('25%')

elseif ModelingProcedure == 2 
     disp('The dataset on working sorption isotherms has been successfully loaded and prepared for analysis');
     X=table2array(data(:,[1,4,5,6]));
     [rows, cols]=size(X);
     cv=cvpartition(size(X,1),'HoldOut',0.25);
     Xtrain=X(training(cv),1:3);
     Ytrain=X(training(cv),4);
     Xtest=X(test(cv),1:3);
     Ytest=X(test(cv),4);
     % Define the parameter grid for Random Search optimization
     Cvalues=[0.1, 1, 10, 100]; % Regularization parameter values
     kernels={'linear', 'gaussian', 'polynomial'}; % Available kernel functions
     epsilonvalues=[0.01, 0.1, 0.2, 0.5]; % Epsilon values for the SVM regression model
     bestRMSE=inf; % Initialize the best RMSE to infinity for comparison
     bestC=0; % Initialize the best C parameter
     bestepsilon=0; % Initialize the best epsilon parameter
     bestkernel=''; % Initialize the best kernel function
     bestmodel=[]; % Placeholder for the best fitted model
     % Random Search Procedure - Randomly sample combinations of the hyperparameters
     numsearches=50; % Set the number of random search iterations
     % Initialize a cell array to store results
     results=cell(numsearches,4);
        for i=1:numsearches
            % Randomly select values from the hyperparameter grid
            C=Cvalues(randi(length(Cvalues))); % Randomly select a C value
            kernel=kernels{randi(length(kernels))}; % Randomly select a kernel function
            epsilon=epsilonvalues(randi(length(epsilonvalues))); % Randomly select an epsilon value
            % Train the SVM regression model with the randomly selected hyperparameters
            svmmodel=fitrsvm(Xtrain, Ytrain, 'KernelFunction', kernel,'BoxConstraint', C, 'Epsilon', epsilon, 'Standardize', true);
            % Make predictions using the trained model for training and testing sets
            Ytrainpred=predict(svmmodel, Xtrain);  % Predicted values for the training data
            Ytestpred=predict(svmmodel, Xtest);    % Predicted values for the test data
            % Calculate RMSE (Root Mean Squared Error) for the test data
            RMSEtest=sqrt(mean((Ytest-Ytestpred).^2));  % RMSE for the test set
            % Store the parameter combination and corresponding performance metrics in the cell array
            results{i,1}=C;         % Store C
            results{i,2}=epsilon;     % Store epsilon
            results{i,3}=kernel;      % Store kernel
            results{i,4}=RMSEtest;    % Store RMSE for test set
            % If the current model yields a better RMSE, update the best model
            if RMSEtest<bestRMSE
                bestRMSE=RMSEtest;
                bestC=C;
                bestepsilon=epsilon;
                bestkernel=kernel;
                bestmodel=svmmodel;
            end
        end
        % Output the best model's parameters and RMSE for the test set
        fprintf('Optimal SVM model parameters:\n');
        fprintf('C: %.2f, Epsilon: %.2f, Kernel: %s\n', bestC, bestepsilon, bestkernel);
        fprintf('Minimum RMSE for the test set: %.4f\n', bestRMSE);
        % Obtain predictions for the training and test sets using the best model
        Ytrainpredbest=predict(bestmodel, Xtrain);
        Ytestpredbest=predict(bestmodel, Xtest);
        % Compute RMSE for the training and testing sets
        RMSEtrainbest=sqrt(mean((Ytrain-Ytrainpredbest).^2)); % RMSE for the training set
        RMSEtestbest=sqrt(mean((Ytest-Ytestpredbest).^2)); % RMSE for the test set
        % Calculate MRE (Mean Relative Error) for the training and testing sets
        MREtrainbest=mean(abs((Ytrain-Ytrainpredbest)./Ytrain))*100; % MRE for the training set
        MREtestbest=mean(abs((Ytest-Ytestpredbest)./Ytest))*100;   % MRE for the test set
        % Calculate R² (R-squared) for the training and testing sets
        R2trainbest=(1-sum((Ytrain-Ytrainpredbest).^2)/sum((Ytrain-mean(Ytrain)).^2))*100; % R² for training
        R2testbest=(1-sum((Ytest-Ytestpredbest).^2)/sum((Ytest-mean(Ytest)).^2))*100;   % R² for testing
        % Output the performance metrics for the best model
        fprintf('Training RMSE: %.4f\n', RMSEtrainbest);
        fprintf('Test RMSE: %.4f\n', RMSEtestbest);
        fprintf('Training MRE: %.4f%%\n', MREtrainbest);
        fprintf('Test MRE: %.4f%%\n', MREtestbest);
        fprintf('Training R²: %.4f\n', R2trainbest);
        fprintf('Test R²: %.4f\n', R2testbest);
        % Plot the experimental vs predicted Y values for both the training and testing sets
        f=figure;
        %%Set Colors
        n1=[124 68 79]/256;n2=[159 82 85]/256;n3=[225 106 84]/256;n4=[243 158 96]/256;n5=[58 57 96]/256;n6=[94 104 109]/256;n7=[169 191 168]/256;n8=[250 255 197]/256;
        % Adding the table of optimal model parameters and RMSE
        columnNames={'Optimal hyperparameters', 'Training (75%)', 'Validation (25%)'};
        rowNames={'C', 'Epsilon', 'Kernel function', 'RMSE', 'MRE (%)', 'R²(%)'};
        data={bestC, [], []; 
                bestepsilon, [], []; 
                bestkernel, [], [];
                [], RMSEtrainbest, RMSEtestbest;
                [], MREtrainbest, MREtestbest;
                [], R2trainbest, R2testbest};
        % Create table in the subplot
        tablePosition=[180 660 480 142];
        uitable('Data', data, 'ColumnName', columnNames, 'RowName', rowNames, 'Position', tablePosition,'FontSize',10);
        titlePosition = [tablePosition(1), tablePosition(2) + tablePosition(4) + 10, tablePosition(3), 20]; % Ajustar la posición
        uicontrol('Style', 'text', 'String', 'Optimal SVM model hyperparameters and goodness of fit', ...
                  'Position', titlePosition, 'FontSize', 12, 'FontWeight', 'bold', 'BackgroundColor', get(f, 'Color'), ...
                  'HorizontalAlignment', 'center');
        subplot(3,2,2)
        C=cell2mat(results(:,1));
        Epsilon=cell2mat(results(:,2));
        Kernel=results(:,3);
        RMSE=cell2mat(results(:,4));
        kernel_types=unique(Kernel);
        colors = {'r', 'b', 'g'}; 
        view(3); 
        hold on;
        for i=1:length(kernel_types)
            idx=strcmp(Kernel, kernel_types{i});
            C_kernel=C(idx);
            Epsilon_kernel=Epsilon(idx);
            RMSE_kernel=RMSE(idx);
            X=[ones(size(C_kernel)), C_kernel, Epsilon_kernel, C_kernel .* Epsilon_kernel];
            b=X\RMSE_kernel; 
            [C_grid, Epsilon_grid]=meshgrid(linspace(min(C), max(C), 30), linspace(min(Epsilon), max(Epsilon), 30));
            X_pred=[ones(numel(C_grid),1), C_grid(:), Epsilon_grid(:), (C_grid(:) .* Epsilon_grid(:))];
            RMSE_pred=X_pred * b;
            RMSE_grid=reshape(RMSE_pred, size(C_grid));
            surfc(C_grid, Epsilon_grid, RMSE_grid, 'FaceAlpha', 0.5, 'EdgeColor', 'none', 'FaceColor', colors{i}, 'DisplayName', kernel_types{i});
        end
        xlabel('C');
        ylabel('Epsilon');
        zlabel('Predicted RMSE');
        title('Response Surfaces for Different Kernel Functions');
        colormap jet;
        colorbar;
        legend(kernel_types{1},'',kernel_types{2},'',kernel_types{3},'', 'Location', 'Best');
        shading interp;
        hold off;
        subplot(3,2,3);plot(Xtrain(:,3), Ytrain, 's', 'Color', n1, 'MarkerFaceColor', n1);hold on;
        plot(Xtrain(:,3), Ytrainpredbest, '.', 'Color', n8, 'MarkerFaceColor', n8);hold off;xlabel('a_w');ylabel('X_e (%d.b.)');legend('Experimental (75%)','Predicted (75%) by SVM')
        subplot(3,2,4);plot(Xtest(:,3), Ytest, 's', 'Color', n2, 'MarkerFaceColor', n2);hold on;
        plot(Xtest(:,3), Ytestpredbest, '.', 'Color', n4, 'MarkerFaceColor', n4);hold off;xlabel('a_w');ylabel('X_e (%d.b.)');legend('Experimental (25%)','Predicted (25%) by SVM')
        subplot(3,2,5);plot(Ytrain, Ytrainpredbest, 's', 'Color', n3, 'MarkerFaceColor', n3);hold on;
        plot([min(Ytrain) max(Ytrain)],[min(Ytrainpredbest) max(Ytrainpredbest)],'k--');hold off;xlabel('Experimental X_e (%d.b.)');ylabel('Predicted X_e (%d.b.)');legend('75%')
        subplot(3,2,6);plot(Ytest, Ytestpredbest, 's', 'Color', n5, 'MarkerFaceColor', n5);hold on;
        plot([min(Ytest) max(Ytest)],[min(Ytestpredbest) max(Ytestpredbest)],'k--');hold off;xlabel('Experimental X_e (%d.b.)');ylabel('Predicted X_e (%d.b.)');legend('25%')
end