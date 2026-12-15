# Formal Review: Tools a Programmer Can Use to Manipulate Large Data Sets for Data Analysis

**Prepared for:** the Board of Yearlight Data Services (YDS) Limited
**Author:** Mohsin Abdullah Khan
**Student ID:** S-12-00028280
**Unit:** Unit 24 — Advanced Programming for Data Analysis
**Purpose:** To inform the road collision analysis project (Learning Outcome 1)

## 1. Introduction

The YDS Executive Board requested this review prior to the commencement of the road collision analysis project. The brief states that the CTO is willing to accept a more up-to-date, relevant or extensive data set in place of the one originally supplied, which is why this project uses the STATS19 road collision data for 2024 rather than the Eurostat cloud-storage table. The data is a file containing 100,927 records (called stats19_2024.csv). It is relevant to BCD because road-risk data is used by insurers, fleet operators, logistics firms and local councils, all potential customers for a cloud service that stores and analyses their data. The client wishes to know where serious collisions occur, and when they occur, to enable efforts to prevent them to be targeted where they are most needed. I've considered three aspects of what a data analysis language offers, how it can be used in conjunction with a general purpose language, and how code in different languages can be linked while a program is executing, both for the purpose of speeding up the heavy calculations and in order to operate directly on the objects of the analysis. The data presented are based on documentary data and peer reviewed sources all formatted in Harvard style.

## 2. What is the definition of "large" for a data set?

Having a large file size does not mean the data set is large. Volume, velocity and variety (Deitel, 2020) are typically the terms used to describe it. The amount of data (volume) determines if it can fit into the computer's memory. Whether it is to be processed in batches or continuously as a stream is determined by velocity (how fast it arrives). The number of different kinds of data is what determines if one table is sufficient. The STATS19 file is large due to the number of collision records (100,927) and the number of fields it includes, such as coded weather, road type, light conditions and collision severity. Typically these files are in the form of a CSV or spreadsheet. They have to be analysed by hand which is a slow process and errors can be easily made, therefore code is required.

Real-life examples of the size of big data. The DfT road safety open data (UK Government, 2024) consists of three separate files for collisions, vehicles and casualties, each containing one row for every data record. Netflix analyzes countless viewing habits to determine what to recommend. The UK's Office for National Statistics (ONS) releases data on health and population which needs to be summarised prior to release. All of these data sets can not be comprehended on sight. They are useful when they are automatically processed to be repeated. Thus the programmer must load, clean, restructure, summarise, model and present the data and maintain a record of the operations performed.

## 3. Functions of a data analysis language.

A data analysis language provides a quick, concise, readable language for accomplishing what you want with data. R is designed on this concept, vector arithmetic, subset/transform/aggregate, and factors, are the base for data frames. These tasks are transformed into easy to use action verbs by the dplyr package: select, filter, mutate, group_by, summarise and arrange (R Project, n.d.; Wickham et al., 2019). This is what pandas can do in python. It has DataFrame indexing, groupby, merge and pivot_table (McKinney, 2010) capabilities. SQL does something similar, but it is a query language: you specify the desired result through SELECT, WHERE, GROUP BY, HAVING and window functions, like LAG(), ROW_NUMBER() (Viescas, 2018).

The main task functions can be classified as follows:

1. Loading data: loading data from all data sources (cvs, excel, data base, api) into one common structure.
2. Cleaning and checking: handling missing values, correcting the data type, removing duplicate values and verifying values are consistent with reasonable limits.
3. Reshaping: reshape into wide and long layout, link tables, create new variables.
4. Summary data: median, mean, minimum, maximum and standard deviation for each group (Cooksey, 2020; Vetter, 2017).
5. Inference and modelling: hypothesis tests and tests of association, correlation, regression and forecasting (Biau et al., 2010; Mishra et al., 2019).
6. Presentation: tables & charts that are easily understood by technically & non-technically literate readers (Knaflic, 2015).

This project requires functions 1-4 and 6; function 5 is optional and will be used to investigate relationship between speed limit and accident severity. These steps are short and easy to read when written in an analysis language, but it's not all that they can do. The handling of files, the logging, setting up and errors, and the user interface, are generally handled better in a general-purpose language.

## 4. When to use a data analysis language with a general programming language; how to achieve this interaction.

There are 4 typical methods on how to couple an analysis language with a general-purpose language like Python, Java or C#.

The first one is a query interface within the same process. The sqlite3 module in Python is a standard means of communicating with databases, known as the DB-API. It allows for a program to communicate with a database engine contained within the program and receive results back as tuples (Python Software Foundation, n.d.a). This is the easiest, and most dependable link: SQL does the summarising and Python controls what happens, and when it happens. In a similar fashion, the JDBC of Java is designed.

The second one is a language binding, a bridge between two languages; the pandas DataFrame can be converted into an R data.frame and vice versa (Gautier, 2023; R Studio, n.d.). This provides access to specialist statistics packages without a need to change to another language. The drawbacks are that the versions of the two libraries have to be compatible.

The third is to split of the work in a number of distinct processes or services. A general-purpose language program can be used to execute an analysis program as a standalone process that communicates via files or standard I/O or provides it as a REST service (one other programs can call over a network). The languages remain totally distinct, working well for live production systems, but exchanging data between the languages is time-consuming.

The fourth one is a common file method. Parquet and Arrow store the data in columns, which means that the data can be exchanged between different programs quickly, without conversion from one format to another (Apache Arrow, n.d.). For instance, a Python program can create a parquet file, and then read by an R or Spark program.

## 5. Run time linkage of code

It's not exactly the same thing to call a library as to link code during execution of a program. Dynamic linking: Foreign-Function-Interface (FFI) - allows code to be compiled in a different language and loaded into a running program. The BLAS and LAPACK libraries are used by both NumPy and R for linear algebra, and are both Fortran and C based. This implies that very quick compiled code (Deitel, 2020) could be executed by one line of Python. Using either of the two libraries, it is possible to write a Python program that calls a C function you've written yourself, and similarly, Rcpp lets one write an R program that calls a C function you've written yourself (Eddelbuettel and François, 2011). This is just one of the ways to accelerate heavy work without having to re-write the entire application.

Bindings also enable you to interact with analysis objects, not only by invoking functions; they give you the flexibility to work with analysis objects as you like. A Python program can hold on to an R data frame or vector, run an R analysis on it and read the results from the fitted model. PySpark enables to use Python to control a Spark cluster (group of computers) running on Java Virtual Machine (JVM) via a connector named Py4J. The (shared) DataFrames are large and remain in the JVM and Python provides the instructions (Armbrust et al., 2015). There is another alternative, though: DuckDB is an SQL analysis engine that you can embed in your program, and query pandas DataFrames from where they live, without moving them (DuckDB, n.d.).

The advantages and disadvantages of each of these options is discussed below: Separate processes/services are easier to move from computer to computer, but slower. Shared column-based formats are good at storing lots of data, but require a conversion step. In the case of a small internal tool—a built-in SQL engine is a good option. If you'd be using a platform that's going to be used throughout the entire company, it is worth using a distributed engine like Spark.

## 6. Good coding techniques

A tidy code is essential for a reliable analysis. Small functions with one function do one thing can be easily tested. Clear names and comments tell what the code does, version control maintains a history of the changes, and automated tests demonstrate that the data can change and cleaning and calculations will still work. Logging of what was loaded, what was rejected and which settings were used (DataCamp, 2023). It is particularly critical to check input here: If the date is misread or if a collision row is loaded twice, the client won't receive the correct answer without any obvious indication. The tool developed for this project is in line with these practices.

## 7. Conclusion

Sentences are short in analysis languages, which are used to clean, summarise, model and present data. Control, connectivity to other systems and reliability are added to general purpose languages. The two are best used when they are connected when the program is running, via a built-in engine, binding, or another process or a shared, column-based format. In the case of the STATS19 road collision data, Python with built-in SQL proves to be an easy, efficient and repeatable solution. If a lot of data accumulates, R, Spark or compiled code may be implemented in the future.

## References

Apache Arrow (n.d.) *Apache Arrow: A cross-language development platform for in-memory data* [online]. Available at: https://arrow.apache.org/ (Accessed: 6 December 2026).

Armbrust, M., Xin, R.S., Lian, C., Huai, Y., Liu, D., Bradley, J.K., Meng, X., Kaftan, T., Franklin, M.J. and Zaharia, M. (2015) 'Spark SQL: Relational data processing in Spark', *Proceedings of the 2015 ACM SIGMOD International Conference on Management of Data*, pp.1383–1394.

Biau, D.J., Jolles, B.M. and Porcher, R. (2010) 'P value and the theory of hypothesis testing: an explanation for new researchers', *Clinical Orthopaedics and Related Research*, 468(3), pp.885–892.

Cooksey, R.W. (2020) *Descriptive Statistics for Summarising Data*. Singapore: Springer.

DataCamp (2023) *Coding Best Practices and Guidelines for Better Code* [online]. Available at: https://www.datacamp.com/tutorial/coding-best-practices-and-guidelines (Accessed: 6 December 2026).

Deitel, P. (2020) *Intro to Python for Computer Science and Data Science*. London: Pearson.

DuckDB (n.d.) *DuckDB: An in-process SQL OLAP database management system* [online]. Available at: https://duckdb.org/ (Accessed: 6 December 2026).

Eddelbuettel, D. and François, R. (2011) 'Rcpp: Seamless R and C++ integration', *Journal of Statistical Software*, 40(8), pp.1–18.

Gautier, L. (2023) *rpy2: Python and R together* [online]. Available at: https://rpy2.github.io/doc/v3.5.x/html/index.html (Accessed: 6 December 2026).

Knaflic, C.N. (2015) *Storytelling with Data*. New Jersey: John Wiley & Sons.

McKinney, W. (2010) 'Data Structures for Statistical Computing in Python', *Proceedings of the 9th Python in Science Conference*, pp.56–61.

Mishra, P., Pandey, C.M., Singh, U., Keshri, A. and Sabaretnam, M. (2019) 'Selection of appropriate statistical methods for data analysis', *Annals of Cardiac Anaesthesia*, 22(3), pp.297–301.

Python Software Foundation (n.d.a) *sqlite3 — DB-API 2.0 interface for SQLite databases* [online]. Available at: https://docs.python.org/3/library/sqlite3.html (Accessed: 6 December 2026).

R Project (n.d.) *What is R?* [online]. Available at: https://www.r-project.org/about.html (Accessed: 6 December 2026).

R Studio (n.d.) *reticulate: R interface to Python* [online]. Available at: https://rstudio.github.io/reticulate/ (Accessed: 6 December 2026).

UK Government (2024) *Road Safety Data (STATS19)* [online]. Available at: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data (Accessed: 8 December 2026).

Vetter, T.R. (2017) 'Descriptive Statistics: Reporting the Answers to the 5 Basic Questions of Who, What, Why, When, Where, and a Sixth, So What?', *Anesthesia & Analgesia*, 125(5), pp.1797–1802.

Viescas, J.L. (2018) *SQL Queries for Mere Mortals*. 4th edn. London: Addison-Wesley.

Wickham, H., François, R., Henry, L. and Müller, K. (2019) *dplyr: A Grammar of Data Manipulation* [online]. Available at: https://dplyr.tidyverse.org/ (Accessed: 6 December 2026).
