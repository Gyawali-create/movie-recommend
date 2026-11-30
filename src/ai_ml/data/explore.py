from ai_ml.models.recommender import load_data
# Explore the data
df = load_data()
print(df.shape)

print(df.head())

print(df.isna().sum())
print(df["vote_average"].describe())


print(df["genre_list"].str.split(", ").explode().value_counts().head(10))