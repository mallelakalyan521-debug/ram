import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

try:
    import seaborn as sns
    sns.set_style('whitegrid')
except ImportError:
    sns = None
    print('Warning: seaborn is not installed. Plotting will use matplotlib only.')

plt.rcParams['figure.figsize'] = (10, 6)


def load_data(file_path='ecommerce_sales_data.csv'):
    """Load e-commerce sales data from a CSV file."""
    df = pd.read_csv(file_path, parse_dates=['Order_Date'])
    return df


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create derived time and margin features for analysis."""
    df = df.copy()
    df['Year'] = df['Order_Date'].dt.year
    df['Month'] = df['Order_Date'].dt.month
    df['Month_Year'] = df['Order_Date'].dt.to_period('M').astype(str)
    df['Profit_Margin'] = df['Profit'] / df['Sales'].replace({0: np.nan})
    df['Profit_Margin'] = df['Profit_Margin'].fillna(0)
    df['Sales_per_Unit'] = df['Sales'] / df['Quantity']
    return df


def clean_data(df: pd.DataFrame):
    """Perform data cleaning, imputation, and anomaly removal."""
    df = df.copy()
    df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')

    summary = {
        'initial_rows': len(df),
        'duplicates': int(df.duplicated().sum()),
        'negative_sales': int((df['Sales'] < 0).sum()),
        'extreme_quantity': int((df['Quantity'] > 50).sum()),
        'missing_segment': int(df['Segment'].isna().sum()),
        'missing_customer_name': int(df['Customer_Name'].isna().sum()),
        'missing_profit': int(df['Profit'].isna().sum()),
    }

    df = df.drop_duplicates()
    df = df[df['Sales'] >= 0]
    df = df[df['Quantity'] <= 50]

    default_segment = df['Segment'].mode().iloc[0]
    df['Segment'] = df['Segment'].fillna(default_segment)
    df['Customer_Name'] = df['Customer_Name'].fillna('Unknown Customer')

    avg_margin = (
        df.loc[df['Profit'].notna() & (df['Sales'] > 0)]
        .assign(Margin=lambda x: x['Profit'] / x['Sales'])
        .groupby('Category')['Margin']
        .mean()
        .to_dict()
    )

    def fill_profit(row):
        if pd.isna(row['Profit']):
            margin = avg_margin.get(row['Category'], 0.25)
            return round(row['Sales'] * margin, 2)
        return row['Profit']

    df['Profit'] = df.apply(fill_profit, axis=1)
    df = create_features(df)
    summary['clean_rows'] = len(df)
    return df, summary


def summary_statistics(df: pd.DataFrame):
    """Print and return core descriptive statistics."""
    stats = {
        'total_sales': df['Sales'].sum(),
        'total_profit': df['Profit'].sum(),
        'average_sales': df['Sales'].mean(),
        'average_profit_margin': df['Profit_Margin'].mean(),
        'unique_customers': df['Customer_ID'].nunique(),
        'unique_products': df['Product_ID'].nunique(),
        'time_range': (df['Order_Date'].min(), df['Order_Date'].max()),
    }
    print('=== Summary Statistics ===')
    for key, value in stats.items():
        print(f'{key}: {value}')
    return stats


def save_chart(fig, filename, output_folder='charts'):
    """Ensure chart folder exists and save the figure."""
    os.makedirs(output_folder, exist_ok=True)
    file_path = os.path.join(output_folder, filename)
    fig.tight_layout()
    fig.savefig(file_path, dpi=200)
    plt.close(fig)
    print(f'Saved chart: {file_path}')


def plot_bar(ax, values, labels, title, xlabel, ylabel, color=None, horizontal=True):
    if sns is not None:
        if horizontal:
            sns.barplot(x=values, y=labels, palette=color, ax=ax)
        else:
            sns.barplot(x=labels, y=values, palette=color, ax=ax)
    else:
        if horizontal:
            ax.barh(labels, values, color='tab:blue')
        else:
            ax.bar(labels, values, color='tab:blue')
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


def plot_line(ax, x, y, label, marker='o', color=None):
    if sns is not None:
        sns.lineplot(x=x, y=y, marker=marker, label=label, ax=ax, color=color)
    else:
        ax.plot(x, y, marker=marker, label=label, color=color)
    ax.legend()


def plot_box(ax, data, labels, title, xlabel, ylabel, color=None):
    if sns is not None:
        sns.boxplot(x=data, y=labels, palette=color, ax=ax)
    else:
        ax.boxplot(data, vert=False)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


def plot_heatmap(ax, corr, title):
    if sns is not None:
        sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f', ax=ax)
    else:
        im = ax.imshow(corr, cmap='coolwarm', vmin=-1, vmax=1)
        fig = ax.get_figure()
        fig.colorbar(im, ax=ax)
        for i in range(corr.shape[0]):
            for j in range(corr.shape[1]):
                ax.text(j, i, f'{corr.iloc[i, j]:.2f}', ha='center', va='center', color='black')
    ax.set_title(title)
    ax.set_xticks(range(len(corr)))
    ax.set_yticks(range(len(corr)))
    ax.set_xticklabels(corr.columns, rotation=45, ha='right')
    ax.set_yticklabels(corr.columns)


def plot_sales_by_category(df: pd.DataFrame, output_folder='charts'):
    grouped = df.groupby('Category')['Sales'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    plot_bar(ax, grouped.values, grouped.index, 'Total Sales by Category', 'Sales ($)', 'Category', color='Paired')
    save_chart(fig, 'sales_by_category.png', output_folder)


def plot_sales_by_segment(df: pd.DataFrame, output_folder='charts'):
    grouped = df.groupby('Segment')['Sales'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    plot_bar(ax, grouped.values, grouped.index, 'Total Sales by Customer Segment', 'Sales ($)', 'Segment', color='viridis')
    save_chart(fig, 'sales_by_segment.png', output_folder)


def plot_top_products(df: pd.DataFrame, output_folder='charts', top_n=10):
    grouped = df.groupby('Product_Name')['Sales'].sum().sort_values(ascending=False).head(top_n)
    fig, ax = plt.subplots(figsize=(12, 7))
    plot_bar(ax, grouped.values, grouped.index, f'Top {top_n} Products by Sales', 'Sales ($)', 'Product Name', color='magma')
    save_chart(fig, 'top_products_by_sales.png', output_folder)


def plot_monthly_trend(df: pd.DataFrame, output_folder='charts'):
    monthly = (
        df.groupby(pd.Grouper(key='Order_Date', freq='ME'))
        .agg({'Sales': 'sum', 'Profit': 'sum'})
        .reset_index()
    )
    fig, ax = plt.subplots()
    plot_line(ax, monthly['Order_Date'], monthly['Sales'], 'Sales', marker='o', color='tab:blue')
    plot_line(ax, monthly['Order_Date'], monthly['Profit'], 'Profit', marker='o', color='tab:orange')
    ax.set_title('Monthly Sales and Profit Trend')
    ax.set_xlabel('Order Date')
    ax.set_ylabel('Amount ($)')
    save_chart(fig, 'monthly_sales_profit_trend.png', output_folder)
    return monthly


def plot_profit_margin_by_category(df: pd.DataFrame, output_folder='charts'):
    fig, ax = plt.subplots()
    plot_box(ax, df['Profit_Margin'], df['Category'], 'Profit Margin Distribution by Category', 'Profit Margin', 'Category', color='coolwarm')
    save_chart(fig, 'profit_margin_by_category.png', output_folder)


def plot_payment_method_breakdown(df: pd.DataFrame, output_folder='charts'):
    grouped = df['Payment_Method'].value_counts()
    fig, ax = plt.subplots()
    ax.pie(grouped.values, labels=grouped.index, autopct='%1.1f%%', startangle=140, colors=plt.cm.Pastel1.colors)
    ax.set_title('Payment Method Distribution')
    save_chart(fig, 'payment_method_distribution.png', output_folder)


def plot_region_sales(df: pd.DataFrame, output_folder='charts'):
    grouped = df.groupby('Region')['Sales'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    plot_bar(ax, grouped.values, grouped.index, 'Total Sales by Region', 'Sales ($)', 'Region', color='cubehelix')
    save_chart(fig, 'sales_by_region.png', output_folder)


def plot_correlation_matrix(df: pd.DataFrame, output_folder='charts'):
    numeric = df[['Sales', 'Quantity', 'Discount', 'Profit', 'Profit_Margin', 'Sales_per_Unit']]
    corr = numeric.corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    plot_heatmap(ax, corr, 'Correlation Matrix for Numeric Variables')
    save_chart(fig, 'correlation_matrix.png', output_folder)


def forecast_sales(df: pd.DataFrame, output_folder='charts', forecast_periods=6):
    monthly = (
        df.groupby(pd.Grouper(key='Order_Date', freq='ME'))
        .agg({'Sales': 'sum'})
        .reset_index()
        .sort_values('Order_Date')
        .reset_index(drop=True)
    )
    X = np.arange(len(monthly))
    y = monthly['Sales'].values
    coeff = np.polyfit(X, y, 1)
    future_index = np.arange(len(monthly), len(monthly) + forecast_periods)
    future_sales = np.polyval(coeff, future_index)

    last_month = monthly['Order_Date'].iloc[-1]
    next_periods = pd.period_range(last_month + pd.offsets.MonthEnd(1), periods=forecast_periods, freq='M')
    forecast_df = pd.DataFrame({
        'Month_Year': next_periods.strftime('%Y-%m'),
        'Forecast_Sales': np.round(future_sales, 2)
    })

    fig, ax = plt.subplots()
    plot_line(ax, monthly['Order_Date'], monthly['Sales'], 'Historical Sales', marker='o', color='tab:blue')
    future_dates = [period.to_timestamp('M') for period in next_periods]
    plot_line(ax, future_dates, forecast_df['Forecast_Sales'], 'Forecast Sales', marker='o', color='tab:green')
    ax.set_title('Sales Forecast for Next 6 Months')
    ax.set_xlabel('Month')
    ax.set_ylabel('Sales ($)')
    save_chart(fig, 'sales_forecast.png', output_folder)
    return forecast_df, coeff


def main():
    df = load_data('ecommerce_sales_data.csv')
    clean_df, clean_summary = clean_data(df)
    summary_statistics(clean_df)

    print('\n=== Data Cleaning Summary ===')
    for key, value in clean_summary.items():
        print(f'{key}: {value}')

    plot_sales_by_category(clean_df)
    plot_sales_by_segment(clean_df)
    plot_top_products(clean_df)
    plot_monthly_trend(clean_df)
    plot_profit_margin_by_category(clean_df)
    plot_payment_method_breakdown(clean_df)
    plot_region_sales(clean_df)
    plot_correlation_matrix(clean_df)

    forecast_df, coeff = forecast_sales(clean_df)
    print('\n=== Forecast Summary ===')
    print(f'Linear trend slope: {coeff[0]:.2f} sales per month')
    print(forecast_df.to_string(index=False))

    print('\nAnalysis complete. Charts are saved in the charts/ folder.')


if __name__ == '__main__':
    main()
