let
    Source = Csv.Document(File.Contents(DataFolder & "/DimProduct.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"sku", type text},
        {"product_name", type text},
        {"category", type text}
    }, "en-US")
in
    Typed
