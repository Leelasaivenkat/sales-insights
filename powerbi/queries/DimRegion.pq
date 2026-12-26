let
    Source = Csv.Document(File.Contents(DataFolder & "/DimRegion.csv"), [Delimiter=",", Columns=1, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"region", type text}
    }, "en-US")
in
    Typed
