let
    Source = Csv.Document(File.Contents(DataFolder & "/DimChannel.csv"), [Delimiter=",", Columns=1, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"channel", type text}
    }, "en-US")
in
    Typed
