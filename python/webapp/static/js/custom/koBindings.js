// Custom knockout bindings
ko.bindingHandlers.clock = {
    update: function (element, valueAccessor) {
        var timer = setInterval(function() { 
            var myDate = new Date().toTimeString().replace(/.*(\d{2}:\d{2}:\d{2}).*/, "$1");
            $(element).text(myDate);
        }, 1000);
    }
};
ko.bindingHandlers.timer = {
    update: function (element, valueAccessor) {
        var observable = valueAccessor();
        var timer = setInterval(function() { 
            var seconds = observable() + 1;
            observable(seconds);
            var second = seconds % 60;
            var hour = parseInt(seconds / 3600);
            var minute = parseInt(seconds / 60) - hour*60;
            var elapsedTime = formatNumber(hour) + ":" + formatNumber(minute) + ":" + formatNumber(second);
            $(element).text(elapsedTime);
        }, 1000);
    }
};

ko.bindingHandlers.number = {
    symbol: ko.observable(''),
    precision: ko.observable(2),
    update: function(element, valueAccessor, allBindingsAccessor) {
        return ko.bindingHandlers.text.update(element,function(){
            var value = +(ko.unwrap(valueAccessor()) || 0),
            symbol = ko.unwrap(allBindingsAccessor().symbol !== undefined ? allBindingsAccessor().symbol: ko.bindingHandlers.number.symbol),
            precision = ko.unwrap(allBindingsAccessor().precision !== undefined ? allBindingsAccessor().precision: ko.bindingHandlers.number.precision);
            if (symbol == '')
                return value.toFixed(precision).replace(/(\d)(?=(\d{3})+\.)/g, "$1,");
            else
                return value.toFixed(precision).replace(/(\d)(?=(\d{3})+\.)/g, "$1,") + " " + symbol;
        });
    }
};

ko.bindingHandlers.datetime = {
    format: ko.observable('full'),
    update: function(element, valueAccessor, allBindingsAccessor) {
        var value = (ko.unwrap(valueAccessor()) || 'NA');
        var format = ko.unwrap(allBindingsAccessor().format !== undefined ? allBindingsAccessor().format: ko.bindingHandlers.datetime.format);
        var dateTime = value.split(" ");
        if (format == 'break')
            return ko.bindingHandlers.html.update(element,function(){
                return dateTime[0] + "<br/>" + dateTime[1];
            });
        else
            return ko.bindingHandlers.text.update(element,function(){
                if (format == 'date' && dateTime.length == 2)
                    return dateTime[0];
                else if (format == 'time' && dateTime.length == 2)
                    return dateTime[1];
                else if (format == 'break' && dateTime.length == 2)
                    return dateTime[0] + "<br/>" + dateTime[1]
                else
                    return value;
            });
    }
};

ko.bindingHandlers.game = {
    separator: ko.observable('vs'),
    update: function(element, valueAccessor, allBindingsAccessor) {
        return ko.bindingHandlers.html.update(element,function(){
            var value = (ko.unwrap(valueAccessor()) || []),
            separator = ko.unwrap(allBindingsAccessor().separator !== undefined ? allBindingsAccessor().separator: ko.bindingHandlers.game.separator);
            if (value.length == 2)
                return value[0] + " <strong>" + separator + "</strong> " + value[1];
            else
                return 'NA';
        });
    }
};

ko.bindingHandlers.rate = {
    update: function(element, valueAccessor, allBindingsAccessor) {
        return ko.bindingHandlers.css.update(element,function(){
            var value = (ko.unwrap(valueAccessor()) || "C");
            if (value == "A")
                return "rating rating-success";
            else if (value == "B")
                return "rating rating-warning";
            else
                return "rating rating-danger";
        });
    }
};

ko.bindingHandlers.score = {
    format: ko.observable('full'),
    update: function(element, valueAccessor, allBindingsAccessor) {
        return ko.bindingHandlers.html.update(element,function(){
            var value = ko.unwrap(valueAccessor());
            var format = ko.unwrap(allBindingsAccessor().format !== undefined ? allBindingsAccessor().format: ko.bindingHandlers.score.format);
            var summary = value['summary'];
            var details = value['details'];
            if (details != null && format == 'full')
                return "<table border='0'><tbody><tr><td><b>" + summary[0] + "&nbsp;</b></td>" + details[0].map(function(num) {  return "<td>&nbsp;" + num + "</td>"; }).join('') + 
                    "</tr><tr><td><b>"  + summary[1] + "&nbsp;</b></td>" + details[1].map(function(num) {  return "<td>&nbsp;" + num + "</td>"; }).join('') + "</tr></tbody></table>";
            else
                return summary.join(' - ');
        });
    }
};

ko.bindingHandlers.report = {
    update: function(element, valueAccessor, allBindingsAccessor) {
        return ko.bindingHandlers.html.update(element,function(){
            var report = ko.unwrap(valueAccessor())['response'];
            var fieldNames = $("#report-fields").children("option").filter(":selected").map(function(){return $(this).text();}).get();
            var fieldValues = $("#report-fields").children("option").filter(":selected").map(function(){return $(this).val();}).get();
            var axisNames = $("#report-axis").children("option").filter(":selected").map(function(){return $(this).text();}).get();;
            var axisValues = $("#report-axis").children("option").filter(":selected").map(function(){return $(this).val();}).get();;
            var sorting = $("#report-sort").children("option").filter(":selected");
            var html =  "<table class=\"table table-bordered\">" +
                        "<thead>" +
                        "<tr class=\"table-header\">" +
                        "<th>" + axisNames.join("</th><th>") + "</th>" +
                        "<th>" + fieldNames.join("</th><th>") + "</th>" +
                        "</tr>" + 
                        "</thead>" +
                        "<tbody>";
            for (var idx = 0; idx < report.length; idx++) {
                html += "<tr>" +
                        axisValues.map(function(field) {
                            return "<td>" + getReportAxisValue(report[idx], field, axisValues) + "</td>";
                        }).join("") +
                        fieldValues.map(function(field) {
                            var value = report[idx][field];
                            value = (value === +value && value !== (value|0)) ? value.toFixed(2) : value;
                            return "<td>" + value + "</td>";
                        }).join("") +
                        "</tr>";
            }
            html +=     "</tbody>" + 
                        "</html>";
            return html;
        });
    }
};