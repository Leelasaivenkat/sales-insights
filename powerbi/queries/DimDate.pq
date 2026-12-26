let
    Source = Csv.Document(File.Contents(DataFolder & "/DimDate.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"date", type date},
        {"year", Int64.Type},
        {"month_number", Int64.Type},
        {"month", type text},
        {"year_month", type text},
        {"quarter", type text}
    }, "en-US")
in
    Typed
