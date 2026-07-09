with dates as (
    select distinct observed_date
    from {{ ref('stg_market_prices') }}
)

select
    observed_date as date_key,
    observed_date,
    year(observed_date) as year_number,
    month(observed_date) as month_number,
    day(observed_date) as day_number,
    dayofweek(observed_date) as day_of_week_number,
    dayname(observed_date) as day_name
from dates
