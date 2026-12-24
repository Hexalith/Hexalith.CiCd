using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using Shouldly;

namespace Hexalith.Platform.Secrets.Authority.Tests;

// Supplemental test for the published Authority assembly. The tagged fixture
// signals Open, which can return before the worker reaches the blocking read.
public sealed class BlockedReadTests
{
    [Fact]
    public async Task CancelledRequestsHoldEverySlotUntilBlockedReadsFinish()
    {
        const string channel = "offline-administrator-channel";
        const string id = "cancelled-read";
        const int workers = AdministratorChannelTokenReader.MaximumWorkers;
        CancellationToken test = TestContext.Current.CancellationToken;
        using var cancellation = CancellationTokenSource.CreateLinkedTokenSource(test);
        using var client = CancellationTokenSource.CreateLinkedTokenSource(test);
        var gate = new object();
        var blocked = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var finished = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        string sentinel = Guid.NewGuid().ToString("N");
        int opens = 0, reads = 0, faults = 0;
        bool released = false;

        void HoldRead()
        {
            lock (gate)
            {
                if (++reads == workers) { blocked.SetResult(); }
                if (!released && !Monitor.Wait(gate, TimeSpan.FromSeconds(20)))
                {
                    throw new TimeoutException("Read fixture was never released.");
                }
            }
        }

        var reader = new AdministratorChannelTokenReader(
            _ => Interlocked.Increment(ref opens) <= workers
                ? new FaultingStream(HoldRead, sentinel)
                : new MemoryStream(Encoding.UTF8.GetBytes(channel)),
            TimeSpan.FromSeconds(15),
            () => { if (Interlocked.Increment(ref faults) == workers) { finished.SetResult(); } });
        await using var server = await AuthorityHttpFixture.StartWithCancellation(false, reader, cancellation.Token);
        AuthorityState state = await server.State.Repository.ReadAsync(test);
        using var request = new HttpRequestMessage(HttpMethod.Post, "admin/operations");
        request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", server.AdministratorToken);
        request.Headers.Add("authority-admin-token", channel);
        request.Headers.Add("fixture-cancellable", "true");
        request.Headers.Add("fixture-request-id", id);
        request.Content = JsonContent.Create(new AuthorityAdministration(id, state.Revision,
            "PublishProfile", Profile: server.State.Profile), options: AuthorityJson.Options);

        Task<HttpResponseMessage> http = server.Client.SendAsync(request, client.Token);
        Task<bool>[] callers = Enumerable.Range(1, workers - 1)
            .Select(_ => reader.MatchesAsync(server.AdministratorFile, channel, cancellation.Token)).ToArray();
        try
        {
            await blocked.Task.WaitAsync(TimeSpan.FromSeconds(8), test);
            // Acquiring the gate proves the last reader released it in Monitor.Wait.
            lock (gate) { reads.ShouldBe(workers); }
            // Cancel the client first. Signalling the server first can return an
            // HTTP response before HttpClient processes its cancellation.
            http.IsCompleted.ShouldBeFalse();
            client.Cancel();
            await Should.ThrowAsync<OperationCanceledException>(() => http.WaitAsync(TimeSpan.FromSeconds(2), test));
            cancellation.Cancel();
            foreach (Task<bool> caller in callers)
            {
                await Should.ThrowAsync<OperationCanceledException>(() => caller.WaitAsync(TimeSpan.FromSeconds(2), test));
            }
            await server.RequestCompleted(id).WaitAsync(TimeSpan.FromSeconds(5), test);
            Task<bool> next = reader.MatchesAsync(server.AdministratorFile, channel, test);
            next.IsCompleted.ShouldBeTrue();
            await Should.ThrowAsync<IOException>(() => next);
            opens.ShouldBe(workers);
            faults.ShouldBe(0);
        }
        finally
        {
            lock (gate)
            {
                released = true;
                Monitor.PulseAll(gate);
            }
        }
        await finished.Task.WaitAsync(TimeSpan.FromSeconds(5), test);
        (await reader.MatchesAsync(server.AdministratorFile, channel, test)).ShouldBeTrue();
        (await server.State.Repository.ReadAsync(test)).Audit.ShouldBeEmpty();
        server.Diagnostics.Contains(sentinel, StringComparison.Ordinal).ShouldBeFalse();
    }

    private sealed class FaultingStream(Action hold, string sentinel) : MemoryStream
    {
        public override int Read(Span<byte> buffer)
        {
            hold();
            throw new IOException(sentinel);
        }
    }
}
