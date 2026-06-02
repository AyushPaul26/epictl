string bpm_name = "WBC_OrderHed";
bool traceLog = false;
bool debugLog = true;
bool logging = false;

var result =
    (Tuple<System.Boolean>)
        this.InvokeFunction("WBCFunctions", "GetDebugState", Tuple.Create("ORDER"));
bool debug = result.Item1;

// debug = callContextClient.CurrentUserId == "zmyers";

// logging function
Action<string, string, string> Log = (msg, logLevel, subModule) =>
{
    if (!debug)
    {
        return;
    }
    if (traceLog)
    {
        string timestamp = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss");
        string log_msg = $"{bpm_name} | {timestamp} | {msg}";
        Ice.Diagnostics.Log.WriteEntry(log_msg);
    }

    string fullModule = bpm_name;
    if (!string.IsNullOrEmpty(subModule))
    {
        fullModule += $".{subModule}";
    }
    this.InvokeFunction(
        "WBCLogger",
        "LogMessage",
        Tuple.Create(fullModule, "DATADIR", logLevel, callContextClient.CurrentUserId, msg, "")
    );
};

Action<string, string> LogError = (msg, subModule) =>
{
    Log(msg, "ERROR", subModule);
};

Action<string, string> LogWarning = (msg, subModule) =>
{
    Log(msg, "WARNING", subModule);
};

Action<string, string> LogInfo = (msg, subModule) =>
{
    Log(msg, "INFO", subModule);
};

Action<string, string> LogDebug = (msg, subModule) =>
{
    if (!debugLog)
    {
        return;
    }
    Log(msg, "INFO", subModule);
};

const string TaggedExceptionKey = "WBC_BPMs.Tag";

Func<Exception, bool> IsTaggedException = (ex) =>
{
    return ex != null && ex.Data.Contains(TaggedExceptionKey);
};

Action<string> ThrowTagged = (message) =>
{
    var ex = new InvalidOperationException(message);
    ex.Data[TaggedExceptionKey] = true;
    ex.Data["BPM"] = bpm_name;
    ex.Data["User"] = callContextClient.CurrentUserId;
    throw ex;
};

Func<int, Erp.Tables.Customer> GetCustomer = (CustNum) =>
{
    return Db
        .Customer.Where(c => c.Company == callContextClient.CurrentCompany && c.CustNum == CustNum)
        .FirstOrDefault();
};

Func<int, string, Erp.Tables.CustMFBill> GetCustMFBill = (CustNum, PayBTFlag) =>
{
    return Db
        .CustMFBill.Where(c =>
            c.Company == callContextClient.CurrentCompany
            && c.CustNum == CustNum
            && c.PayBTFlag == PayBTFlag
        )
        .FirstOrDefault();
};

Func<int, string, Erp.Tables.ShipTo> GetShipTo = (CustNum, ShipToNum) =>
{
    return Db
        .ShipTo.Where(s =>
            s.Company == callContextClient.CurrentCompany
            && s.CustNum == CustNum
            && s.ShipToNum == ShipToNum
        )
        .FirstOrDefault();
};

Func<string, Erp.Tables.MiscChrg> GetMiscCharge = (miscChargeCode) =>
{
    return Db
        .MiscChrg.Where(m =>
            m.Company == callContextClient.CurrentCompany && m.MiscCode == miscChargeCode
        )
        .FirstOrDefault();
};

Func<Erp.Tables.OrderHed, string, Erp.Tables.MiscChrg> GetMiscChargeForOrder = (
    order,
    miscChargeCode
) =>
{
    string subModule = "GetMiscChargeForOrder";
    LogInfo($"Getting misc charge {miscChargeCode} for order {order.OrderNum}", subModule);

    var miscChrg = GetMiscCharge(miscChargeCode);

    if (miscChrg == null)
    {
        LogError($"No misc charge found for {miscChargeCode}", subModule);
        return null;
    }

    LogInfo($"Misc charge {miscChargeCode} found, will add to order {order.OrderNum}", subModule);
    return miscChrg;
};

Func<int, Erp.Tables.RlsHead> GetRlsHead = (CustNum) =>
{
    return Db
        .RlsHead.Where(r => r.Company == callContextClient.CurrentCompany && r.CustNum == CustNum)
        .FirstOrDefault();
};

/*
  Uses the ECCType i.e. the "Business Model" on customer entry
  to determine the number of working days to add to the order date
  to get the need by date.
*/
Func<string, int> DetermineNeedByDays = (ECCType) =>
{
    string subModule = "DetermineNeedByDays";
    LogDebug($"Determining need by days for ECCType '{ECCType}'", subModule);
    if (ECCType == "B")
    {
        return 4;
    }
    else if (ECCType == "C")
    {
        return 3;
    }
    return 7;
};

Func<DateTime, int, DateTime> AddWorkingDays = (startDate, workingDaysToAdd) =>
{
    int workingDaysAdded = 0;
    DateTime currentDate = startDate;
    while (workingDaysAdded < workingDaysToAdd)
    {
        currentDate = currentDate.AddDays(1);
        if (
            currentDate.DayOfWeek != DayOfWeek.Saturday
            && currentDate.DayOfWeek != DayOfWeek.Sunday
        )
        {
            workingDaysAdded++;
        }
    }
    return currentDate;
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> NeedByDate = (orderHeader) =>
{
    string subModule = "NeedByDate";
    LogInfo(
        $"Processing order {orderHeader.OrderNum} with rowmod '{orderHeader.RowMod}' and need by date {orderHeader.NeedByDate}",
        subModule
    );

    if (orderHeader.NeedByDate != null)
    {
        LogInfo($"Need by date already set for order {orderHeader.OrderNum}", subModule);
        return;
    }
    if (orderHeader.RequestDate != null)
    {
        LogInfo($"Request date already set for order {orderHeader.OrderNum}", subModule);
        return;
    }

    var customer = GetCustomer(orderHeader.CustNum);
    if (customer == null)
    {
        LogInfo($"No customer found for order {orderHeader.OrderNum}, exiting", subModule);
        return;
    }

    var needByDays = DetermineNeedByDays(customer.ECCType);
    var shipByDays = needByDays - 2;

    DateTime needByDate = AddWorkingDays(DateTime.Now, needByDays);
    DateTime requestDate = AddWorkingDays(DateTime.Now, shipByDays);
    LogInfo($"Adding {needByDays} working days to {DateTime.Now} to get {needByDate}", subModule);
    LogDebug($"Adding {shipByDays} working days to {DateTime.Now} to get {requestDate}", subModule);

    orderHeader.NeedByDate = needByDate;
    orderHeader.RequestDate = requestDate;
};

Func<Erp.Tables.Customer, Erp.Tables.ShipTo, string, string> GetShipToOrCustomerPropertyValue = (
    customer,
    shipTo,
    attributeName
) =>
{
    string returnValue = "";
    if (shipTo != null)
    {
        var shipToProp = shipTo
            .GetType()
            .GetProperty(
                attributeName,
                System.Reflection.BindingFlags.Public
                    | System.Reflection.BindingFlags.Instance
                    | System.Reflection.BindingFlags.IgnoreCase
            );
        if (shipToProp != null)
        {
            var shipToValue = shipToProp.GetValue(shipTo, null);
            var shipToValueString = shipToValue?.ToString() ?? "";
            if (!string.IsNullOrWhiteSpace(shipToValueString))
            {
                returnValue = shipToValueString;
            }
        }
    }
    if (customer != null)
    {
        var custProp = customer
            .GetType()
            .GetProperty(
                attributeName,
                System.Reflection.BindingFlags.Public
                    | System.Reflection.BindingFlags.Instance
                    | System.Reflection.BindingFlags.IgnoreCase
            );
        if (custProp != null)
        {
            var custValue = custProp.GetValue(customer, null);
            var custValueString = custValue?.ToString() ?? "";
            if (!string.IsNullOrWhiteSpace(custValueString))
            {
                returnValue = custValueString;
            }
        }
    }
    return returnValue;
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> CustomerDefaults = (order) =>
{
    string subModule = "CustomerDefaults";
    LogInfo($"Processing customer defaults for order {order.OrderNum}", subModule);
    var customer = GetCustomer(order.CustNum);
    if (customer == null)
    {
        LogInfo($"No customer found for order {order.OrderNum}, exiting", subModule);
        return;
    }
    var shipTo = GetShipTo(order.CustNum, order.ShipToNum);
    string orderKey = $"{order.OrderNum}/{shipTo?.ShipToNum ?? ""}/{customer.CustID}";

    string shipViaCode = GetShipToOrCustomerPropertyValue(customer, shipTo, "ShipViaCode");
    LogInfo($"ShipVia for order {orderKey} is {shipViaCode}", subModule);
    order.ShipViaCode = shipViaCode;

    // if (shipTo.UD_ShipComment_c != "")
    // {
    //     shipComment = shipTo.UD_ShipComment_c;
    // }
    // else
    // {
    //     shipComment = customer.UD_ShipComment_c;
    // }

    string fulfillmentSite = GetShipToOrCustomerPropertyValue(
        customer,
        shipTo,
        "UD_FulfillmentSite_c"
    );
    LogInfo($"Fulfillment site for order {orderKey} is {fulfillmentSite}", subModule);
    order.SetUDField<string>("UD_FulfillmentSite_c", fulfillmentSite);

    string shipComment = GetShipToOrCustomerPropertyValue(customer, shipTo, "UD_ShipComment_c");
    LogInfo($"Ship comment for order {orderKey} is {shipComment}", subModule);
    order.PickListComment = shipComment;
    order.ShipComment = shipComment;

    string dvibPlanNo = GetShipToOrCustomerPropertyValue(customer, shipTo, "UD_DVIBPlanNo_c");
    LogInfo($"DVIB plan number for order {orderKey} is {dvibPlanNo}", subModule);
    order.SetUDField<string>("UD_DVIBPlanNo_c", dvibPlanNo);

    string specialIncentivePlanNo = GetShipToOrCustomerPropertyValue(
        customer,
        shipTo,
        "UD_SpecialIncentivePlanNo_c"
    );
    LogInfo(
        $"Special incentive plan number for order {orderKey} is {specialIncentivePlanNo}",
        subModule
    );
    order.SetUDField<string>("UD_SpecialIncentivePlanNo_c", specialIncentivePlanNo);

    string commissionWarehouseFactorCode = GetShipToOrCustomerPropertyValue(
        customer,
        shipTo,
        "CommissionWarehouseFactorCode_c"
    );
    LogInfo(
        $"Commission warehouse factor code for order {orderKey} is {commissionWarehouseFactorCode}",
        subModule
    );
    order.SetUDField<string>("CommissionWarehouseFactorCode_c", commissionWarehouseFactorCode);

    order.SetUDField<bool>("AllowNonCaseQtys_c", customer.AllowNonCaseQtys_c);
    LogInfo(
        $"Allow non case quantities for order {orderKey} is {customer.AllowNonCaseQtys_c}",
        subModule
    );
    if (customer.ShippingTeam_c != "")
    {
        order.SetUDField<string>("ShippingTeam_c", customer.ShippingTeam_c);
        LogInfo($"Shipping team for order {orderKey} is {customer.ShippingTeam_c}", subModule);
    }
    else
    {
        order.SetUDField<string>("ShippingTeam_c", "DEFAULT");
        LogInfo($"Shipping team for order {orderKey} is DEFAULT", subModule);
    }
    if (order.UD_FulfillmentSite_c == "")
    {
        order.SetUDField<string>("UD_FulfillmentSite_c", "MfgSys");
        LogInfo($"Fulfillment site for order {orderKey} is MfgSys", subModule);
    }
    order.SetUDField<decimal>("UD_PrepaidFreightAmount_c", customer.UD_PrepaidFreightAmount_c);
    LogInfo(
        $"Prepaid freight amount for order {orderKey} is {customer.UD_PrepaidFreightAmount_c}",
        subModule
    );
    order.SetUDField<bool>("UD_OrderReviewRequired_c", customer.UD_OrderReviewRequired_c);
    LogInfo(
        $"Order review required for order {orderKey} is {customer.UD_OrderReviewRequired_c}",
        subModule
    );
    order.SetUDField<bool>("International_c", customer.International_c);
    LogInfo($"International for order {orderKey} is {customer.International_c}", subModule);
    if (fulfillmentSite != "MfgSys")
    {
        order.SetUDField<bool>("IsRDSOrder_c", false);
        LogInfo(
            $"Setting IsRDSOrder_c to false for order {orderKey} because fulfillment site is not MfgSys",
            subModule
        );
    }
    else
    {
        order.SetUDField<bool>("IsRDSOrder_c", customer.IsRDSCustomer_c);
        LogInfo($"Is RDS order for order {orderKey} is {customer.IsRDSCustomer_c}", subModule);
    }
    order.SetUDField<bool>("CreditAuthRequired_c", customer.CreditAuthRequired_c);
    LogInfo(
        $"Credit authorization required for order {orderKey} is {customer.CreditAuthRequired_c}",
        subModule
    );
    order.SetUDField<bool>("OutboundEDI_c", customer.OutboundEDI_c);
    LogInfo($"Outbound EDI for order {orderKey} is {customer.OutboundEDI_c}", subModule);
    order.SetUDField<bool>("InboundEDI_c", customer.InboundEDI_c);
    LogInfo($"Inbound EDI for order {orderKey} is {customer.InboundEDI_c}", subModule);

    order.SetUDField<string>("MemberID_c", customer.MemberID_c);
    LogInfo($"Member ID for order {orderKey} is {customer.MemberID_c}", subModule);

    order.SetUDField<bool>("OrderReadyToFulfill_c", customer.OrderReadyToFulfill_c);
    order.ReadyToFulfill = customer.OrderReadyToFulfill_c;
    LogInfo(
        $"Order Ready to fulfill for order {orderKey} is {customer.OrderReadyToFulfill_c}",
        subModule
    );

    order.SetUDField<bool>("CustomerDefaultsApplied_c", true);
};

Action<List<string>, Erp.Bpm.TempTables.OrderHedTempRow> AddMiscChargesToOrder = (
    miscCharges,
    order
) =>
{
    string subModule = "AddMiscChargesToOrder";
    string miscChargesToAdd = "";
    List<string> existingMiscCodes = order.MiscChargeList_c.Split('~').ToList();
    miscCharges = miscCharges.Where(s => !string.IsNullOrEmpty(s)).ToList();
    existingMiscCodes = existingMiscCodes.Where(s => !string.IsNullOrEmpty(s)).ToList();

    if (existingMiscCodes.Count > 0)
    {
        var allMiscCodes = existingMiscCodes.Concat(miscCharges).Distinct().ToList();
        miscChargesToAdd = string.Join("~", allMiscCodes);
    }
    else
    {
        miscChargesToAdd = string.Join("~", miscCharges);
    }

    LogInfo($"Misc charges to add string value: {miscChargesToAdd}", subModule);

    order.MiscChargeList_c = miscChargesToAdd;
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> AddMiscCharges = (order) =>
{
    string subModule = "AddMiscCharges";
    var customer = GetCustomer(order.CustNum);
    if (customer.MiscChargeList_c == null || customer.MiscChargeList_c == "")
    {
        LogError(
            $"No misc charges to copy for customer {customer.CustID} on order {order.OrderNum}",
            subModule
        );
        return;
    }

    var miscCharges = customer.MiscChargeList_c.Split('~');
    var miscChargeObjects = new List<string>();

    foreach (var miscChargeCode in miscCharges)
    {
        var miscCharge = GetMiscChargeForOrder(order, miscChargeCode);
        if (miscCharge != null)
        {
            LogInfo($"Misc charge {miscChargeCode} found for order {order.OrderNum}", subModule);
            miscChargeObjects.Add(miscCharge.MiscCode);
        }
    }

    if (miscChargeObjects.Count == 0)
    {
        LogInfo(
            $"No misc charges added for customer {customer.CustID} on order {order.OrderNum}",
            subModule
        );
        return;
    }

    LogInfo($"Adding {miscChargeObjects.Count} misc charges to order {order.OrderNum}", subModule);
    AddMiscChargesToOrder(miscChargeObjects, order);
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> NationalAccountTaxes = (orderHed) =>
{
    string subModule = "NationalAccountTaxes";
    LogInfo($"Processing entry {orderHed.OrderNum}", subModule);
    LogDebug(
        $"Getting customer bill to for invoice {orderHed.OrderNum} and bill to customer {orderHed.CustNum}",
        subModule
    );

    // the orderHed.BTCustNum is the bill to customer
    Erp.Tables.RlsHead rlsHead = GetRlsHead(orderHed.BTCustNum);
    if (rlsHead == null)
    {
        LogWarning($"No relationship found for bill to {orderHed.BTCustNum}, exiting", subModule);
        return;
    }
    LogDebug($"Bill to customer {rlsHead.CustNum} found", subModule);
    if (rlsHead.TopCustNum == orderHed.BTCustNum)
    {
        LogWarning(
            $"Relationship matches top level customer {orderHed.BTCustNum} == {rlsHead.TopCustNum}, exiting",
            subModule
        );
        return;
    }

    LogInfo(
        $"Setting bill to customer to {rlsHead.TopCustNum} for order {orderHed.OrderNum}",
        subModule
    );
    orderHed.BTCustNum = rlsHead.TopCustNum;
    orderHed.UseAltBillTo = true;
    orderHed.UseAltBillToID = true;
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> PrepaidDetermination = (order) =>
{
    //log the order number, and whether it was created or updated, and the DocOrderAmt UD field
    string subModule = "PrepaidDetermination";
    LogInfo(
        $"Order {order.OrderNum} was {order.RowMod} and DocOrderAmt is {order.DocOrderAmt}",
        subModule
    );

    //get the customer for the order
    var customer = GetCustomer(order.CustNum);

    //if the order's cost is greater than the customer's prepaid freight amount and the billing override is not set
    //, then we pay for shipping
    if (order.DocOrderAmt > customer.UD_PrepaidFreightAmount_c && !order.UD_BillingEntered_c)
    {
        //mark order for free shipping (we pay for shipping)
        LogInfo($"Order {order.OrderNum} is eligible for free shipping", subModule);
        order.PayFlag = "SHIP";
        order.SetUDField<bool>("PrepaidFreightAmountMet_c", true);

        //set the OrderHed.ShipVia flag on the order, to dictate the shipping method we will use
        // if ((order.UD_TotalWeight_c > 150) || (order.UD_TotalCubicFt_c > 25))
        // {
        //     //if the order is over a certain weight and volume, use BWFR (best way freight)
        //     order.ShipViaCode = "BWFR";
        // }
        // else
        // {
        //     //BWPR (best way parcel)
        //     //otherwise, determine between UGND and FGND
        //     if (order.UD_TotalCubicFt_c <= 10)
        //     {
        //         order.ShipViaCode = "UGND";
        //     }
        //     else
        //     {
        //         order.ShipViaCode = "FGND";
        //     }
        // }
    }
    else
    {
        //mark order for paid shipping (customer pays for shipping)
        LogInfo($"Order {order.OrderNum} is not eligible for free shipping", subModule);
    }
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> QtyUpped = (order) =>
{
    // Prevent recursion
    if (callContextBpmData.Checkbox01 == true)
        return;

    callContextBpmData.Checkbox01 = true;

    string subModule = "QtyUpped";
    LogInfo($"Calling UpdateOrderDtlQuantity for order {order.OrderNum}", subModule);
    this.InvokeFunction("WBCFunctions", "UpdateOrderDtlQuantity", Tuple.Create(order.OrderNum));
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> AssignCPC = (order) =>
{
    string subModule = "AssignCPC";
    bool changed = false;
    LogInfo($"Assigning CPC for order {order.OrderNum}", subModule);
    var customer = GetCustomer(order.CustNum);
    if (customer == null)
    {
        LogInfo($"No customer found for order {order.OrderNum}, exiting", subModule);
        return;
    }
    var shipTo = GetShipTo(order.CustNum, order.ShipToNum);
    string orderKey = $"{order.OrderNum}/{shipTo?.ShipToNum ?? ""}/{customer.CustID}";

    string shipViaCode = GetShipToOrCustomerPropertyValue(customer, shipTo, "ShipViaCode");
    LogInfo($"ShipVia for order {orderKey} is {shipViaCode}", subModule);
    // order.ShipViaCode = shipViaCode;

    string originalPayFlag = order.PayFlag;
    string originalPayAccount = order.PayAccount;

    var payFlag = "";
    if (order.ShipViaCode.StartsWith("F"))
    {
        payFlag = "FEDREC";
    }
    else if (order.ShipViaCode.StartsWith("U"))
    {
        payFlag = "UPSFRCOL";
    }
    // search for this information on the customer
    var dbCustMFBill = Db
        .CustMFBill.Where(g =>
            g.Company == Session.CompanyID
            && g.CustNum == customer.CustNum
            && g.PayBTFlag == payFlag
        )
        .FirstOrDefault();
    if (dbCustMFBill != null)
    {
        order.PayFlag = dbCustMFBill.PayBTFlag;
        order.PayAccount = dbCustMFBill.PayAccount;
        changed = true;
    }
    if (changed)
    {
        LogInfo(
            $"CPC for order {order.OrderNum} changed from {originalPayFlag} to {payFlag}",
            subModule
        );
    }
    else
    {
        LogInfo($"CPC for order {order.OrderNum} did not change from {originalPayFlag}", subModule);
    }
};

Action<Erp.Bpm.TempTables.OrderHedTempRow> DetermineHold = (order) =>
{
    string subModule = "DetermineHold";
    // 2026-01-06: powers that be decided this field was not needed
    // order.OrderHeld = order.UD_OrderReviewRequired_c;

    LogInfo(
        $"Order {order.OrderNum} has credit authorization of {order.CreditAuthRequired_c} and rowmod of {order.RowMod} and user char 1 of {order.UserChar1}",
        subModule
    );
    // 2026-01-15: if you need to throw an exception after the order has been created this is a workaround for that
    // basically logging a temporary state while the first pass of order updates goes through then not doing that ever again
    // if (order.RowMod == IceRow.ROWSTATE_ADDED)
    // {
    //     LogInfo(
    //         $"Order {order.OrderNum} is a first pass, setting flag to {IceRow.ROWSTATE_ADDED}",
    //         subModule
    //     );
    //     order.UserChar1 = IceRow.ROWSTATE_ADDED;
    //     return;
    // }

    // if (order.UserChar1 == IceRow.ROWSTATE_ADDED && order.RowMod != IceRow.ROWSTATE_ADDED)
    // {
    //     LogInfo($"Order {order.OrderNum} is a first pass, clearing flag", subModule);
    //     order.UserChar1 = "";
    //     return;
    // }

    if (order.CreditAuthRequired_c && order.CreditAuth_c == "")
    {
        string errorMessage =
            $"Order {order.OrderNum} has credit authorization required but no credit authorization";
        LogWarning($"{errorMessage}, putting order on hold", subModule);
        order.OrderHeld = true;
    }
};

string module = "Main";
LogInfo("Logging initialized", module);

try
{
    if (callContextBpmData.Character01 == "WBC_OrderHed")
    {
        LogInfo("BPM Context is saying to skip, exiting.", module);
        return;
    }
    else
    {
        callContextBpmData.Character01 = "WBC_OrderHed";
        LogInfo("Setting context of BPM to stop looping of process", module);
    }

    var ordersToProcess = ttOrderHed.Where(x =>
        x.RowMod == IceRow.ROWSTATE_ADDED || x.RowMod == IceRow.ROWSTATE_UPDATED
    );

    LogInfo($"Processing {ordersToProcess.Count()} order headers", module);

    foreach (var order in ordersToProcess)
    {
        LogInfo($"Processing order {order.OrderNum} with rowmod {order.RowMod}", module);
        if (order.RowMod == IceRow.ROWSTATE_ADDED)
        {
            // WBC_CustomerDefaults
            CustomerDefaults(order);

            // WBC_AddMiscCharges
            AddMiscCharges(order);
        }
        // WBC_AssignCPC
        AssignCPC(order);

        // WBC_NeedByDate
        NeedByDate(order);

        // WBC_PrepaidDetermination
        PrepaidDetermination(order);

        // WBC_OrderNatlAcctTaxes
        NationalAccountTaxes(order);

        // WBC_ForceHold
        DetermineHold(order);

        // WBC_QtyUpped
        // QtyUpped(order);
    }

    LogInfo("Committing transaction", module);
}
catch (Exception ex)
{
    if (IsTaggedException(ex))
    {
        throw new BLException(ex.Message);
    }
    LogError($"Error processing: {ex.Message}", module);
}
finally
{
    LogInfo("Logging completed", module);
    callContextBpmData.Character01 = "";
}
