
# STOCK MARKET ANALYSIS

# Sample stock prices
prices = [100, 105, 102, 110, 115, 112, 120, 125, 118, 130]

print("STOCK MARKET ANALYSIS")
print("---------------------")

# Calculate average price
average = sum(prices) / len(prices)

# Find highest and lowest prices
highest = max(prices)
lowest = min(prices)

# Calculate price change
change = prices[-1] - prices[0]

# Calculate percentage change
percentage = (change / prices[0]) * 100

# Display results
print("Stock Prices:", prices)
print("Average Price:", round(average, 2))
print("Highest Price:", highest)
print("Lowest Price:", lowest)
print("Initial Price:", prices[0])
print("Final Price:", prices[-1])
print("Price Change:", change)
print("Percentage Change:", round(percentage, 2), "%")

# Analyze market trend
if prices[-1] > prices[0]:
    print("Market Trend: UPWARD")
elif prices[-1] < prices[0]:
    print("Market Trend: DOWNWARD")
else:
    print("Market Trend: STABLE")
