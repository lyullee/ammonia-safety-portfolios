# RESS ammonia safety portfolios

Python access to the study-created public supplement. It includes the versioned supplementary PDF, selected aggregate data, and plots. The package reproduces access to the published data; the underlying full model, private inputs and third-party raw measurements are outside its scope.

    from ress_ammonia_safety_portfolios import files, read_table, asset
    print(files())
    print(read_table("tables/figure_3d_route_coverage.csv"))
    pdf = asset("RESS_Supplementary_Material.pdf")

The dataset release and scope are available on [GitHub](https://github.com/lyullee/ress-ammonia-safety-portfolios/releases/tag/v1.1.0).
