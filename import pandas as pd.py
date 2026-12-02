import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import statsmodels.api as sm
import scipy.stats as stats
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson

# 1. Impor & Inspeksi Data
df = pd.read_csv('semiconductor_wafer_defect_dataset.csv')
cols = ['temperature_c', 'pressure_torr', 'gas_flow_sccm', 'etch_rate_nm_min']
df_subset = df[cols]

print("Dimensi Data:", df.shape)
print("Total Missing Values:", df.isnull().sum().sum())

# 2. Statistik Deskriptif & Matriks Korelasi
print("\n=== Statistik Deskriptif ===")
print(df_subset.describe().T)
print("\n=== Matriks Korelasi ===")
print(df_subset.corr())

# 3. Visualisasi Scatter Plot 3 Panel
sns.set_theme(style="whitegrid", context="talk")
fig, axes = plt.subplots(1, 3, figsize=(20, 6))

sns.regplot(data=df, x='temperature_c', y='etch_rate_nm_min', ax=axes[0],
            scatter_kws={'alpha': 0.15, 'color': '#3498db'},
            line_kws={'color': '#e74c3c', 'linewidth': 3})
axes[0].set_title("Suhu vs Laju Etsa", fontweight='bold')
axes[0].set_xlabel("Suhu (°C)")
axes[0].set_ylabel("Laju Etsa (nm/min)")

sns.regplot(data=df, x='pressure_torr', y='etch_rate_nm_min', ax=axes[1],
            scatter_kws={'alpha': 0.15, 'color': '#2ecc71'},
            line_kws={'color': '#e74c3c', 'linewidth': 3})
axes[1].set_title("Tekanan vs Laju Etsa", fontweight='bold')
axes[1].set_xlabel("Tekanan (Torr)")
axes[1].set_ylabel("")

sns.regplot(data=df, x='gas_flow_sccm', y='etch_rate_nm_min', ax=axes[2],
            scatter_kws={'alpha': 0.15, 'color': '#9b59b6'},
            line_kws={'color': '#e74c3c', 'linewidth': 3})
axes[2].set_title("Aliran Gas vs Laju Etsa", fontweight='bold')
axes[2].set_xlabel("Aliran Gas (sccm)")
axes[2].set_ylabel("")

plt.suptitle("Analisis Pola Sebaran Data Sensor Terhadap Laju Etsa", fontsize=24, fontweight='bold', y=1.05)
plt.tight_layout()
plt.savefig('scatter_presentation.png', dpi=300, bbox_inches='tight')
plt.show()

# 4. Pemodelan Regresi Linier Berganda (OLS)
X = df[['temperature_c', 'pressure_torr', 'gas_flow_sccm']]
Y = df['etch_rate_nm_min']
X_const = sm.add_constant(X)

model = sm.OLS(Y, X_const).fit()
print(model.summary())

# 5. Uji Asumsi Klasik
residuals = model.resid

ks_stat, ks_pval = stats.kstest(residuals, 'norm', args=(residuals.mean(), residuals.std()))
bp_stat, bp_pval, _, _ = het_breuschpagan(residuals, X_const)
dw_stat = durbin_watson(residuals)

vif_data = pd.DataFrame({
    "Variabel": X_const.columns,
    "VIF": [variance_inflation_factor(X_const.values, i) for i in range(X_const.shape[1])]
})

print(f"\nUji Normalitas (KS) p-value      : {ks_pval:.5f}")
print(f"Uji Heteroskedastisitas (BP) p   : {bp_pval:.5f}")
print(f"Uji Autokorelasi (Durbin-Watson) : {dw_stat:.5f}")
print("\nUji Multikolinieritas (VIF):")
print(vif_data.to_string(index=False))