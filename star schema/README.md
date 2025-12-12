Schema Choice Explanation

The star schema was chosen over snowflake for three reasons: 

1) Simplified query structure with fewer joins improves OLAP performance, 
2) Denormalized dimensions are easier for business users to understand and query directly, and 
3) For this retail scenario, dimension hierarchies are not deep enough to justify snowflake's normalization benefits.