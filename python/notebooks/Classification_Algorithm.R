# Read data files
file_pattern = "\\d+-\\d+-\\d+_\\d+_\\d+_\\d+_classification_results.*csv"
data_files = list.files(pattern=file_pattern, path=c("./"))
data_files = paste(".", data_files, sep="/")
data_files
data = do.call("rbind", lapply(data_files, read.csv, sep=";"))

# Loading libraries
library(ROCR)
library(caret)
library(caTools)

# Exploratory data analysis
head(data)
summary(data)
colnames(data)

# Convert data types
data$bookmaker = as.factor(data$bookmaker)
data$sport = as.factor(data$sport)
data$i_double = as.factor(data$i_double)
data$o_double = as.factor(data$o_double)
data$valid = as.factor(data$valid)
data$label = as.factor(data$label)
data$i_length = as.numeric(data$i_length)
data$o_length = as.numeric(data$o_length)
data$distance = as.numeric(data$distance)
data$longest_substring = as.numeric(data$longest_substring)
summary(data)

# Exclude bet365 (reference bookmaker) from dataframe to train the algorithm
nrow(data)
df = data[data$bookmaker != "bet365",]
nrow(df)

# Splitting the dataframe
set.seed(144)
split = sample.split(df$label, SplitRatio=0.70)
train = subset(df, split == TRUE)
test = subset(df, split == FALSE)

# Train a logistic regression model using all the training data
logistic.model = glm(label ~ +bookmaker +sport +i_double +i_length 
                     +o_double +o_length +distance +longest_substring, 
                     data=df, family="binomial")
summary(logistic.model)

# Selecting significant features
logistic.model = glm(label ~ +sport +i_double +o_double +distance 
                     +longest_substring, data=df, family="binomial")
summary(logistic.model)

# Baseline model
confusionMatrix(df$label, df$valid)

# Evaluation
predictions = predict(logistic.model, newdata=df, type="response")
label_predictions = ifelse(predictions >= 0.5, 1, 0)
label_predictions = as.factor(label_predictions)
results = table(df$label, label_predictions)
results
confusionMatrix(df$label, label_predictions)
ROCRpred = prediction(predictions, df$label)
as.numeric(performance(ROCRpred, "auc")@y.values)

# Training on train dataset
logistic.model = glm(label ~ +sport +i_double +o_double +distance 
                     +longest_substring, data=train, family="binomial")
summary(logistic.model)

# Baseline model
confusionMatrix(test$label, test$valid)

# Evaluation
predictions = predict(logistic.model, newdata=test, type="response")
label_predictions = ifelse(predictions >= 0.5, 1, 0)
label_predictions = as.factor(label_predictions)
results = table(test$label, label_predictions)
results
confusionMatrix(test$label, label_predictions)
ROCRpred = prediction(predictions, test$label)
as.numeric(performance(ROCRpred, "auc")@y.values)

# How to calculate probabilities
# Coefficients (with sport):
# (Intercept)       -1.86274
# sportFootball     -1.14474
# i_double1          3.62470
# o_double1          2.63226
# distance          -0.27241
# longest_substring  0.74006
calculateProbability <- function(coef, row) {
    logit <- logistic.model$coefficients[1]
    if (row["sport"] == "Football") {
        logit <- logit + logistic.model$coefficients[2]
    }
    if (row["i_double"] == "1") {
        logit <- logit + logistic.model$coefficients[3]
    }
    if (row["o_double"] == "1") {
        logit <- logit + logistic.model$coefficients[4]
    }
    logit <- logit + logistic.model$coefficients[5] * row["distance"]
    logit <- logit + logistic.model$coefficients[6] * row["longest_substring"]
    1/(1+exp(-logit))
}

# It works!!
row_index <- 1:10
test[row_index, ]
predictions[row_index]
test$predictions = predictions
# calculateProbability(logistic.model$coefficients, test[row_index,])


# Checking some results
test$prob <- predictions
test[1:10,]

# Regression trees
library(rpart)
library(rpart.plot)

cart.model <- rpart(label ~ sport +i_double +o_double +distance 
                    +longest_substring, data=train, cp=0.0)
prp(cart.model)

predictions <- predict(cart.model, newdata=test, type="class")
confusionMatrix(test$label, predictions)


######################################################################
# Post hoc analysis
######################################################################

# Read data files
file_pattern = "\\d+-\\d+-\\d+_\\d+_\\d+_\\d+_classification2_results.*csv"
data_files = list.files(pattern=file_pattern, path=c("./"))
data_files = paste(".", data_files, sep="/")
data_files
data = do.call("rbind", lapply(data_files, read.csv, sep=";"))


# Exploratory data analysis
head(data)
summary(data)
colnames(data)

# Convert data types
data$bookmaker = as.factor(data$bookmaker)
data$sport = as.factor(data$sport)
data$i_double = as.factor(data$i_double)
data$o_double = as.factor(data$o_double)
data$valid = as.factor(data$valid)
data$label = as.factor(data$label)
data$i_length = as.numeric(data$i_length)
data$o_length = as.numeric(data$o_length)
data$distance = as.numeric(data$distance)
data$probability = as.numeric(data$probability)
data$longest_substring = as.numeric(data$longest_substring)
summary(data)
nrow(data)
ncol(data)

# Evaluation
confusionMatrix(data$label, data$valid)

# New values
new_threshold <- 0.4
data$valid2 <- ifelse(data$probability > new_threshold, 1, 0)
confusionMatrix(data$label, data$valid2)
